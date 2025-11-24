from sqlalchemy.orm import declarative_base
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from application.models.database import DB_SESSION

MODEL = declarative_base(name="MODEL")
MODEL.query = DB_SESSION.query_property()


@dataclass
class ClassifiedDocument(MODEL):
    __tablename__ = "classified_documents"

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    original_file_name: str = Column(String(255), nullable=False)
    stored_file_name: str = Column(String(255), nullable=False, unique=True)
    storage_path: str = Column(String(500), nullable=False)
    file_extension: str = Column(String(200), nullable=False, index=True)
    file_type: str = Column(String(50), nullable=False, index=True)
    uploaded_by: int = Column(Integer, nullable=False, index=True)
    uploaded_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)
    ocr_text: Optional[str] = Column(Text, nullable=True)   ##
    category: str = Column(String(100), nullable=False, index=True)


def format_as_get_response_classify(doc: ClassifiedDocument, uploader_name: str) -> dict[str, object]:
    return {
        "doc_id": doc.id,
        "category": doc.category,
        "original_file_name": doc.original_file_name,
        "file_extension": doc.file_extension,
        "uploaded_by": uploader_name,
        "uploaded_at": doc.uploaded_at.strftime("%Y-%m-%d %H:%M:%S"),
        "file_path": doc.storage_path.replace("\\", "/"),
        "ocr_text": doc.ocr_text
    }