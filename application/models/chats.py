from sqlalchemy.orm import declarative_base
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from sqlalchemy import Column, Integer, Text, DateTime
from application.models.database import DB_SESSION

MODEL = declarative_base(name='MODEL')
MODEL.query = DB_SESSION.query_property()


@dataclass
class ChatHistory(MODEL):
    __tablename__ = 'chat_history'

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    doc_id: int = Column(Integer, nullable=False, index=True)   
    user_id: int = Column(Integer, nullable=False, index=True)  
    question: str = Column(Text, nullable=False)
    answer: str = Column(Text, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)



def format_as_get_response(chat: ChatHistory, user_name: Optional[str] = None) -> dict[str, object]:
    return {
        "id": chat.id,
        "doc_id": chat.doc_id,
        "user_id": chat.user_id,
        "user_name": user_name,  
        "question": chat.question,
        "answer": chat.answer,
        "created_at": chat.created_at.strftime("%Y-%m-%d %H:%M:%S")
    }
