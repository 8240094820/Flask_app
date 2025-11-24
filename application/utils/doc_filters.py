# application/utils/doc_filters.py
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Query
from application.models.documents import Documents
from application.models.document_classifications import ClassifiedDocument

from datetime import datetime
import pytz

def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse a date string (YYYY-MM-DD) into UTC datetime. Return None if invalid or missing."""
    if not date_str:
        return None
    try:
        # Convert to datetime at 00:00 UTC for from_date
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        dt_utc = dt.replace(tzinfo=pytz.UTC)  # set timezone as UTC
        return dt_utc.replace(tzinfo=None)    # remove tzinfo for SQLAlchemy comparison
    except ValueError:
        return None



def apply_doc_filters(
    query: Query,
    ext: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
) -> Query:
    """Apply filters to documents query based on ext, from_date, to_date."""
    
    if ext:
        # normalize extensions like 'jpg, png, pdf'
        query = query.filter(Documents.file_extension.ilike(ext.lower()))

    if from_date:
        query = query.filter(Documents.created_date >= from_date)

    if to_date:
        # include docs uploaded up to end of that day
        end_of_day = to_date.replace(hour=23, minute=59, second=59)
        query = query.filter(Documents.created_date <= end_of_day)

    return query




def apply_doc_filters_classify(
    query: Query,
    ext: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
) -> Query:
    """Apply filters to documents query based on ext, from_date, to_date."""
    
    if ext:
        # normalize extensions like 'jpg, png, pdf'
        query = query.filter(ClassifiedDocument.file_extension.ilike(ext.lower()))

    if from_date:
        query = query.filter(ClassifiedDocument.uploaded_at >= from_date)

    if to_date:
        # include docs uploaded up to end of that day
        end_of_day = to_date.replace(hour=23, minute=59, second=59)
        query = query.filter(ClassifiedDocument.uploaded_at <= end_of_day)

    return query
