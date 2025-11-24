from sqlalchemy.orm import Query
from sqlalchemy.sql import func
from application.models.user import UserAccess
from application.models.role import Role
from sqlalchemy.orm import Query
from application.models.documents import Documents
from application.models.chats import ChatHistory
from application.models.document_classifications import ClassifiedDocument
#from typing import Optional


# For count
def get_count(query: Query) -> int:
    count_query = query.statement.with_only_columns(func.count(1))
    count: int = query.session.execute(count_query).scalar()
    return count

# For page limit
def set_limit_offset(query: Query, page: int = 0, page_size: int = 10) -> Query:
    if page_size:
        query = query.limit(page_size)
    if page:
        query = query.offset((page - 1) * page_size)
    return query

# For sort in Users
def set_sort_order_user(query: Query, sort_column: str, sort_order: str) -> Query:
    if sort_column == 'Name' and sort_order == 'asc':
        query = query.order_by(UserAccess.name)
    elif sort_column == 'Email' and sort_order == 'asc':
        query = query.order_by(UserAccess.email)
    elif sort_column == 'Email':
        query = query.order_by(UserAccess.email.desc())
    elif sort_column == 'Role' and sort_order == 'asc':
        query = query.order_by(Role.role_name)
    elif sort_column == 'Role':
        query = query.order_by(Role.role_name.desc())
    elif sort_column == 'Status' and sort_order == 'asc':
        query = query.order_by(UserAccess.active.desc())
    elif sort_column == 'Status':
        query = query.order_by(UserAccess.active.desc())

    return query


# For document sort
def set_sort_order_doc(query: Query, sort_column: str, sort_order: str) -> Query:
    if sort_column == "original_file_name":
        return query.order_by(Documents.original_file_name.asc() if sort_order == "asc" else Documents.original_file_name.desc())
    elif sort_column == "ext":
        return query.order_by(Documents.file_extension.asc() if sort_order == "asc" else Documents.file_extension.desc())
    elif sort_column == "page_no":
        return query.order_by(Documents.page_no.asc() if sort_order == "asc" else Documents.page_no.desc())
    elif sort_column == "who_uploaded":
        return query.order_by(Documents.created_by.asc() if sort_order == "asc" else Documents.created_by.desc())
    else:  # when_uploaded / default
        return query.order_by(Documents.created_date.asc() if sort_order == "asc" else Documents.created_date.desc())

# For Chat histoty sort
def set_sort_order_chat(query: Query, sort_column: str, sort_order: str) -> Query:
    """Apply sorting on ChatHistory based on sort_column and sort_order."""
    if sort_column == "id":
        return query.order_by(ChatHistory.id.asc() if sort_order == "asc" else ChatHistory.id.desc())
    elif sort_column == "date":
        return query.order_by(ChatHistory.created_at.asc() if sort_order == "asc" else ChatHistory.created_at.desc())
    else:  # default fallback → date desc
        return query.order_by(ChatHistory.created_at.desc())
    

# For Classify document sort
def classify_sort_order_doc(query: Query, sort_column: str, sort_order: str) -> Query:
    if sort_column == "original_file_name":
        return query.order_by(ClassifiedDocument.original_file_name.asc() if sort_order == "asc" else ClassifiedDocument.original_file_name.desc())
    elif sort_column == "ext":
        return query.order_by(ClassifiedDocument.file_extension.asc() if sort_order == "asc" else ClassifiedDocument.file_extension.desc())
    elif sort_column == "category":
        return query.order_by(ClassifiedDocument.category.asc() if sort_order == "asc" else ClassifiedDocument.category.desc())
    elif sort_column == "uploaded_by":
        return query.order_by(ClassifiedDocument.uploaded_by.asc() if sort_order == "asc" else ClassifiedDocument.uploaded_by.desc())
    elif sort_column == "doc_id":
        return query.order_by(ClassifiedDocument.id.asc() if sort_order == "asc" else ClassifiedDocument.id.desc())
    
    else:  # when_uploaded / default
        return query.order_by(ClassifiedDocument.uploaded_at.asc() if sort_order == "asc" else ClassifiedDocument.uploaded_at.desc())