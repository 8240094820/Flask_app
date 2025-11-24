from flask import Blueprint, request, jsonify, abort, Response
from typing import Dict, Any, Optional, Tuple
from sqlalchemy import or_
from application.models.database import DB_SESSION
from application.models.chats import ChatHistory, format_as_get_response
from application.models.user import UserAccess
from application.utils.enums import SortOrder, ChatSortColummn
from application.utils.common_utils import get_count, set_limit_offset
from application.utils.common_utils import set_sort_order_chat
# from application.services.logging_service import logging

CHAT_API: Blueprint = Blueprint("stored_api", __name__)

def get_blueprint() -> Blueprint:
    return CHAT_API


@CHAT_API.route("/get_Chat/<int:doc_id>", methods=["GET"])
def get_chat(doc_id: int) -> Response:
    """
    List chats (Q&A) for a document with search, sort, pagination.
    - Admin → all chats for doc
    - Non-admin → only own chats for doc
    """
    # ---- Validate inputs ----
    page_limit: int = int(request.args.get("page_limit", 10))
    page_number: int = int(request.args.get("page_number", 0))
    search_string: Optional[str] = request.args.get("search_string")
    sort_column: Optional[str] = request.args.get("sort_column")
    sort_order: str = request.args.get("sort_order", SortOrder.DESC.value).lower()

    if sort_column and sort_column not in [c.value for c in ChatSortColummn]:
        abort(400, description=f"Invalid sort_column. Allow only: {[c.value for c in ChatSortColummn]}")

    if sort_order not in [c.value for c in SortOrder]:
        abort(400, description=f"Invalid sort_order. Allow only: {[c.value for c in SortOrder]}")

    try:
        current_user = request.user
        user_id: int = current_user.get("user_id")
        roles: list[str] = current_user.get("roles", [])

        # ---- Base query with join to get user name ----
        query = DB_SESSION.query(ChatHistory, UserAccess.name.label("user_name")) \
                          .join(UserAccess, ChatHistory.user_id == UserAccess.id) \
                          .filter(ChatHistory.doc_id == doc_id)

        # Role-based access
        if "Admin" not in roles:
            query = query.filter(ChatHistory.user_id == user_id)

        # ---- Search ----
        if search_string:
            like_str = f"%{search_string}%"
            query = query.filter(
                or_(
                    ChatHistory.question.ilike(like_str),
                    ChatHistory.answer.ilike(like_str)
                )
            )

        # ---- Total records ----
        total_records: int = get_count(query)

        # ---- Sorting ----
        if sort_column:
            query = set_sort_order_chat(query, sort_column, sort_order)
        else:
            query = query.order_by(ChatHistory.created_at.desc())

        # ---- Pagination ----
        chats: list[tuple[ChatHistory, str]] = set_limit_offset(query, page_number, page_limit).all()
        
        # ---- Response ----
        result: Dict[str, Any] = {
            "data": [format_as_get_response(chat, user_name) for chat, user_name in chats],
            "total_records": total_records
        }
        return jsonify(result), 200

    except Exception as e:
        DB_SESSION.rollback()
        if '401 Unauthorized' in str(e):
            abort(401)
        if '403 Forbidden' in str(e):
            abort(403)
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)
