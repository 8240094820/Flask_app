from sqlalchemy.orm import Query, declarative_base
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from application.models.database import DB_SESSION
from sqlalchemy import Column, String 




MODEL = declarative_base(name='MODEL')
MODEL.query = DB_SESSION.query_property()


@dataclass
class Documents(MODEL):
    __tablename__ = 'documents'

    id: int = Column('id', Integer, primary_key=True, autoincrement=True)
    original_file_name: str = Column(String(2000), nullable=False, index=True)
    stored_file_name: str = Column(String(2000), nullable=False, unique=True)
    file_extension: str = Column(String(200), nullable=False, index=True)
    file_type: str = Column(String(50), nullable=False, index=True)   # 'pdf' or 'image'
    page_no: int = Column(Integer, nullable=False, default=1, index=True)
    file_path: str = Column(String(1024), nullable=False)
    ocr_text: Optional[str] = Column(Text, nullable=True)
    created_by: int = Column(Integer, nullable=False, index=True)
    created_date: datetime = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    


def format_as_get_response(doc: Documents, uploader_name: str) -> dict[str, object]:
    return {
        "id": doc.id,
        "original_file_name": doc.original_file_name,
        "file_extension": doc.file_extension,
        "page_no": doc.page_no,
        "uploaded_by": uploader_name,
        "uploaded_at": doc.created_date.strftime("%Y-%m-%d %H:%M:%S"),
        "file_path": doc.file_path.replace("\\", "/"),
        "ocr_text": doc.ocr_text
    }
