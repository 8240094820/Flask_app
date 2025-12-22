from dataclasses import dataclass
from application.utils.utc_current_time_util import  convert_datetime
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from application.models.database import DB_SESSION


MODEL = declarative_base(name='MODEL')
MODEL.query = DB_SESSION.query_property()

@dataclass
class Vtrans(MODEL):
    __tablename__ = "vtrans"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    file_name: str = Column(String(255), nullable=False)
    storage_path: str = Column(String(500), nullable=False)
    location: str = Column(String(500), nullable=False)
    uploaded_by: int = Column(Integer, nullable=False, index=True)
    uploaded_at: datetime = Column(DateTime, nullable=False)

    

# def format_as_get_response_vtrans(vtrans: Vtrans, uploader_name: str) -> dict[str, object]:
#     return {
#         "file_id": vtrans.id,
#         "file_name": vtrans.file_name,
#         "location": vtrans.location,
#         "uploader_name": uploader_name,
#         "uploaded_at": convert_datetime(vtrans.uploaded_at),
#     }