import os
import uuid
import logging
from io import BytesIO
from application.utils.utc_current_time_util import UTC_current_time, convert_datetime
from typing import Tuple, Optional, List
from flask import Blueprint, request, abort, jsonify, Response
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from application.models.user import UserAccess
from application.models.documents import Documents
from application.models.documents import format_as_get_response
import easyocr
from typing import Dict, Any, List, Optional, Tuple
from pdf2image import convert_from_path
from application.models.database import DB_SESSION
from application.conf.config import get_config
from application.utils.file_validators import (
    validate_file_format,
    validate_file_size,
    validate_pdf_page_count
)
#from application.conf.config import  SUPPORTED_FILE_FORMATS, MAX_FILE_SIZE_MB, MAX_PDF_PAGES
from application.utils.doc_filters import apply_doc_filters, parse_date
from application.utils.common_utils import set_sort_order_doc, set_limit_offset, get_count
from application.utils.enums import DocSortColumn, SortOrder




DOC_API: Blueprint = Blueprint("document_ocr_api", __name__)

def get_blueprint() -> Blueprint:
    """Return the OCR API blueprint."""
    return DOC_API

# Initialize EasyOCR reader once
reader = easyocr.Reader(["en"])
config = get_config()


@DOC_API.route("/get_OCR", methods=["POST"])
def get_ocr() -> Response:
    """Upload a document (PDF/image), extract OCR, save to DB, return OCR."""
    current_user = request.user
    user_id: int = current_user.get("user_id")

    if not user_id:
        abort(401, "Unauthorized: Missing or invalid token.")

    if "file" not in request.files:
        abort(400, "No file provided.")
    file: FileStorage = request.files["file"]

    # ---- Validate file ----
    try:
        validate_file_format(file.filename)
        validate_file_size(file)
        validate_pdf_page_count(file)
    except ValueError as ve:
        abort(400, str(ve))   

    try:
        # ---- Prepare storage ----
        original_filename: str = secure_filename(file.filename)
        ext: str = original_filename.rsplit(".", 1)[-1].lower()
        stored_file_name: str = f"{uuid.uuid4()}.{ext}"
        file_type: str = "pdf" if ext == "pdf" else "image"
        file_path: str = os.path.join(config.MEDIA_UPLOAD_FOLDER, stored_file_name)
        os.makedirs(config.MEDIA_UPLOAD_FOLDER, exist_ok=True)
        file.save(file_path)

        # ---- OCR Extraction ----
        ocr_text: str = ""
        page_no: int = 0

        if file_type == "image":
            result: List[str] = reader.readtext(file_path, detail=0)    #detail=0 → means only return recognized text, not bounding boxes or confidence scores.
            ocr_text = "\n".join(result)
            page_no = 1
        else:  # PDF
            images = convert_from_path(file_path)
            page_no = len(images)
            for img in images:
                buf = BytesIO()
                img.save(buf, format="JPEG")
                img_bytes = buf.getvalue()
                result: List[str] = reader.readtext(img_bytes, detail=0)
                ocr_text += "\n".join(result) + "\n"

        # ---- Insert into DB ----
        doc_entry = Documents(
            original_file_name=original_filename,
            stored_file_name=stored_file_name,
            file_extension=ext,
            file_type=file_type,
            page_no=page_no,
            file_path=file_path,
            ocr_text=ocr_text,
            created_by=user_id,
            created_date=UTC_current_time()
        )

        DB_SESSION.add(doc_entry)
        DB_SESSION.commit()

        user = DB_SESSION.query(UserAccess).filter_by(id=doc_entry.created_by).first()
        uploaded_by_name = user.name if user else "Unknown"

        # ---- Response ----
        response_data = {
            "id": doc_entry.id,
            "original_file_name": doc_entry.original_file_name,
            "file_extension": doc_entry.file_extension,
            "page_no": doc_entry.page_no,
            "uploaded_by": uploaded_by_name,
            "uploaded_at": convert_datetime(doc_entry.created_date),
            "file_path": doc_entry.file_path,
            "ocr_text": ocr_text
        }

        return {"message": "OCR extraction successful", "data": response_data}, 201

    except Exception as e:
        DB_SESSION.rollback()
        if '401 Unauthorized' in str(e):
            abort(401)
        if '403 Forbidden' in str(e):
            abort(403)
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)



@DOC_API.route("/get_Docs", methods=["GET"])
def get_docs() -> Tuple[Response, int]:
    """
    List documents with search, sort, filter, pagination.
    - Admin → all docs
    - Non-admin → only own docs
    """
    # ---- Validate inputs ----
    page_limit: int = int(request.args.get("page_limit", 10))
    page_number: int = int(request.args.get("page_number", 0))
    search_string: Optional[str] = request.args.get("search_string")

    sort_column: str= request.args.get("sort_column")
    if sort_column: 
        if sort_column not in [c.value for c in DocSortColumn]: 
            abort(400, description="Invalid sort_column. Allow only: original_file_name, ext, page_no, who_uploaded, created_date") 
        
    sort_order: str = request.args.get("sort_order", "desc").lower() 
    if sort_order not in [c.value for c in SortOrder]: 
        abort(400, description="Invalid sort_order. Allow only: 'asc' or 'desc'.") 

    ext_filter: Optional[str] = request.args.get("ext")
    from_date, to_date = parse_date(request.args.get("from_date")), parse_date(request.args.get("to_date"))
    try:
        current_user = request.user
        user_id: int = current_user.get("user_id")
        roles: list[str] = current_user.get("roles", [])

        # Base query with join to get uploader name
        query = DB_SESSION.query(Documents, UserAccess.name.label("uploader_name")) \
                  .join(UserAccess, Documents.created_by == UserAccess.id)

        # Role-based access
        if "Admin" not in roles:
            query = query.filter(Documents.created_by == user_id)

        # Search
        if search_string:
            query = query.filter(Documents.original_file_name.ilike(f"%{search_string}%"))

        # Filters
        query = apply_doc_filters(query, ext=ext_filter, from_date=from_date, to_date=to_date)

        # Total records
        total_records: int = get_count(query)

        # Sorting
        if sort_column:
            query = set_sort_order_doc(query, sort_column, sort_order)
        else:
            query = query.order_by(Documents.created_date.desc())

        # Pagination
        docs: list[tuple[Documents, str]] = set_limit_offset(query, page_number, page_limit).all()

        # Response
        result: Dict[str, Any] = {
            "data": [format_as_get_response(doc, uploader_name) for doc, uploader_name in docs],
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
