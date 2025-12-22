import logging
import os
import uuid
from application.utils.enums import LocationName
from application.models.user import UserAccess
from application.models.v_trans_data import Vtrans
from application.utils.utc_current_time_util import UTC_current_time, convert_datetime
from application.models.database import DB_SESSION
from flask import Blueprint, request, abort
from werkzeug.utils import secure_filename

from application.conf.config import get_config
from application.utils.file_validators import (
    validate_file_format,
    validate_file_size,
    validate_pdf_page_count,
)


VTRANS_API : Blueprint = Blueprint('v_trans_api', __name__)

def get_blueprint() -> Blueprint:
    return VTRANS_API

config = get_config()

@VTRANS_API.route('/v_upload_document', methods=['POST'])
def v_upload_document():


    current_user = request.user

    user_id : int = current_user.get("user_id")
    if not user_id:
        abort(401, "Unauthorized: Missing or invalid token.")

    file = request.files['file']
    if not file:
        abort(400, "File required.")
    
    location = request.form['location']
    if not location:
        abort(400, description="Location is required.")
    

    valid_locations = [l.value for l in LocationName]
    if location.lower() not in valid_locations:
        abort(400, description="Invalid location provided. Allow locations are: " + ", ".join([l.value for l in LocationName]))


    try:
        validate_file_format(file.filename)
        validate_file_size(file)
        validate_pdf_page_count(file)
    except ValueError as ve:
        abort(400, str(ve))

    try:
        # storage preparation
        file_name: str = secure_filename(file.filename)
        ext: str = file_name.rsplit('.', 1)[-1].lower()
        stored_file_name: str = f"{uuid.uuid4()}.{ext}"
        storage_file_path: str = os.path.join(config.V_TRANS_UPLOAD_SUBFOLDER, stored_file_name)
        os.makedirs(config.V_TRANS_UPLOAD_SUBFOLDER, exist_ok=True)
        file.save(storage_file_path)

        # get uploader name
        user: UserAccess = DB_SESSION.query(UserAccess).filter_by(id=user_id).first()
        uploader_name: str = user.name if user else "Unknown"

        # save to DB
        v_entry = Vtrans(
            file_name=file_name,
            storage_path=storage_file_path,
            location=location,
            uploaded_by=user_id,
            uploaded_at= UTC_current_time()
        )
        DB_SESSION.add(v_entry)
        DB_SESSION.commit()
       
        response_data = {
            "file_id": v_entry.id,
            "file_name": file_name,
            "location": location,
            "uploader_name": uploader_name,
            "uploaded_at": convert_datetime(v_entry.uploaded_at),
        }

        return ({"message": "File uploaded successfully", "data": response_data}, 201)


    except Exception as e:
        DB_SESSION.rollback()
        if '401 Unauthorized' in str(e):
            abort(401)
        if '403 Forbidden' in str(e):
            abort(403)
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)




