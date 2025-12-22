from flask_limiter import Limiter
from sqlalchemy import or_
from application.apis.auth import CONFIG
from application.services.classification_service import classify_document_with_local_llm
from application.utils.common_utils import set_limit_offset, get_count, classify_sort_order_doc
import os
import uuid
import logging
from io import BytesIO
from typing import Dict, Any, List, Optional
from flask import Blueprint, json, request, abort, Response
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from pdf2image import convert_from_path
import easyocr
from application.utils.doc_filters import apply_doc_filters_classify, parse_date
from application.models.user import UserAccess
from application.models.document_classifications import ClassifiedDocument, format_as_get_response_classify
from application.models.database import DB_SESSION
from application.conf.config import get_config
from application.utils.enums import DocClassification, SortOrder
from application.utils.file_validators import validate_file_format, validate_file_size, validate_pdf_page_count, #validate_file_RGB_image
# from application.services.classification_service import classify_document_with_llm
from application.utils.utc_current_time_util import UTC_current_time, convert_datetime
from application.llm_provider import LLMFactory
from application.services.limiter_service import limiter
# from application.utils.image_quality_checker import check_image_quality

# from application.utils.llm_factory import LLMFactory


CLASSIFY_API: Blueprint = Blueprint("classify_document_api", __name__)


def get_blueprint() -> Blueprint:
    return CLASSIFY_API


reader = easyocr.Reader(["en"])
config = get_config()

@CLASSIFY_API.route("/upload_Document", methods=["POST"])
@limiter.limit(CONFIG.ENDPOINT_RATE_LIMITS.get("upload_document"))
def upload_document() -> Response:
    """
    Upload a document (PDF/image), extract OCR, classify with Ollama, store in DB.
    Returns: id, original_file_name, uploaded_by, uploaded_at, category
    """
    current_user = request.user
    user_id: int = current_user.get("user_id")

    if not user_id:
        abort(401, "Unauthorized: Missing or invalid token.")

    if "file" not in request.files:
        abort(400, "No file provided")
    file: FileStorage = request.files["file"]

    # Validate
    try:
        validate_file_format(file.filename)
        validate_file_size(file)
        validate_pdf_page_count(file)
    except ValueError as ve:
        abort(400, str(ve))

    try:
        # Prepare storage
        original_filename: str = secure_filename(file.filename)
        ext: str = original_filename.rsplit(".", 1)[-1].lower()
        stored_file_name: str = f"{uuid.uuid4()}.{ext}"
        file_type: str = "pdf" if ext == "pdf" else "image"
        storage_path: str = os.path.join(config.DOCUMENT_UPLOAD_SUBFOLDER, stored_file_name)
        os.makedirs(config.DOCUMENT_UPLOAD_SUBFOLDER, exist_ok=True)
        file.save(storage_path)

        # OCR Extraction
        ocr_text: str = ""
        if file_type == "image":
            result: List[str] = reader.readtext(storage_path, detail=0)
            ocr_text = "\n".join(result)
        else:  # PDF
            images = convert_from_path(storage_path)
            for img in images:
                buf = BytesIO()
                img.save(buf, format="JPEG")
                img_bytes = buf.getvalue()
                result: List[str] = reader.readtext(img_bytes, detail=0)
                ocr_text += "\n".join(result) + "\n"

        print(ocr_text)
        # category=classify_document_with_local_llm(ocr_text)
        # Classification using LLM Factory
        llm_model = LLMFactory.get_llm()  # automatic pick provider from config
        print(llm_model)
        result: Dict[str, str] = llm_model.get_classification(ocr_text)
        category: str = result["category"]
        print(f"Final Category: {category}")
        # Uploader info
        user: UserAccess = DB_SESSION.query(UserAccess).filter_by(id=user_id).first()
        uploader_name: str = user.name if user else "Unknown"

        # Store in DB
        doc_entry = ClassifiedDocument(
            original_file_name=original_filename,
            stored_file_name=stored_file_name,
            file_extension=ext,
            file_type=file_type,
            storage_path=storage_path,
            uploaded_by=user_id,
            uploaded_at=UTC_current_time(),
            ocr_text=ocr_text,
            category=category
        )
        DB_SESSION.add(doc_entry)
        DB_SESSION.commit()

        response_data = {
            "doc_id": doc_entry.id,
            "original_file_name": doc_entry.original_file_name,
            "uploaded_by": uploader_name,
            "uploaded_at": convert_datetime(doc_entry.uploaded_at),
            "category": category
        }

        return ({"message": "Document uploaded and classified successfully", "data": response_data}), 201

    except Exception as e:
        DB_SESSION.rollback()
        if '401 Unauthorized' in str(e):
            abort(401)
        if '403 Forbidden' in str(e):
            abort(403)
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)






@CLASSIFY_API.route("/documents", methods=["GET"])
def list_classified_documents() -> Response:
    """
    List all classified documents with role-based access.
    Admins see all documents, regular users see only their own uploads.
    """
    page_limit: int = int(request.args.get("page_limit", 10))
    page_number: int = int(request.args.get("page_number", 0))
    search_string: Optional[str] = request.args.get("search_string")
    sort_column: str= request.args.get("sort_column")
    sort_order: str = request.args.get("sort_order", "desc").lower()
    ext_filter: Optional[str] = request.args.get("ext")

    if sort_column and sort_column not in [c.value for c in DocClassification]: 
            abort(400, description="Invalid sort_column. Allow only: original_file_name,category, file_extension, uploaded_by, uploaded_at") 
        
    if sort_order not in [c.value for c in SortOrder]: 
        abort(400, description="Invalid sort_order. Allow only: 'asc' or 'desc'.")
    
    
    from_date, to_date = parse_date(request.args.get("from_date")), parse_date(request.args.get("to_date"))
    try:
        current_user = request.user
        user_id: int = current_user.get("user_id")
        roles: list[str] = current_user.get("roles", [])

        # Base query with join to get uploader name
        query = DB_SESSION.query(ClassifiedDocument, UserAccess) \
                  .join(UserAccess, ClassifiedDocument.uploaded_by == UserAccess.id)

        # Role-based access
        if "Admin" not in roles:
            query = query.filter(ClassifiedDocument.uploaded_by == user_id)

        # Search
        if search_string:
            query = query.filter(ClassifiedDocument.category.ilike(f"%{search_string}%"))
        
        # Filters
        query = apply_doc_filters_classify(query, ext=ext_filter, from_date=from_date, to_date=to_date)

        # Total records
        total_records: int = get_count(query)

        # Sorting
        if sort_column:
            query = classify_sort_order_doc(query, sort_column, sort_order)
        else:
            query = query.order_by(ClassifiedDocument.uploaded_at.desc())
        # Pagination
        docs: list= set_limit_offset(query, page_number, page_limit).all() 

        # Response
        result: Dict[str, Any] = {
    "data": [
        format_as_get_response_classify(doc, uploader_name)
        for doc, uploader_name in docs
    ],
    "total_records": total_records
}
        return (result), 200 
    except Exception as e:
        DB_SESSION.rollback()
        if '401 Unauthorized' in str(e):
            abort(401)
        if '403 Forbidden' in str(e):
            abort(403)
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)






# @CLASSIFY_API.route("/check_image_quality_demo", methods=["POST"])
# def check_image_quality_demo() -> Response:
#     """
#     Demo endpoint: Check uploaded image clarity and legibility using Pillow.
#     Does NOT connect to DB.
#     """
#     if "file" not in request.files:
#         abort(400, "No file uploaded for quality check.")

#     file: FileStorage = request.files["file"]

#     # Validate uploaded file format, size, and pages (you already have this logic)
#     try:
#         validate_file_format(file.filename)
#         validate_file_size(file)
#         validate_pdf_page_count(file)
#         validate_file_RGB_image(file)
#     except ValueError as ve:
#         abort(400, str(ve))

#     # Save file temporarily for analysis
#     ext: str = file.filename.rsplit(".", 1)[-1].lower()
#     temp_path: str = f"/tmp/{uuid.uuid4()}.{ext}"
#     os.makedirs("/tmp", exist_ok=True)
#     file.save(temp_path)

#     # Analyze image quality
#     ok, message = check_image_quality(temp_path)

#     if not ok:
#         return {"status": "error", "message": message}, 400

#     return {"status": "success", "message": message}, 200