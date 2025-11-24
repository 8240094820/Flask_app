from flask import Blueprint, request, jsonify, Response, abort
from typing import Dict, Any
from application.models.database import DB_SESSION
from application.models.chats import ChatHistory
from application.models.documents import Documents
from application.services.logging_service import logging
import ollama
import json

CHAT_API: Blueprint = Blueprint("chat_api", __name__)

def get_blueprint() -> Blueprint:
    return CHAT_API


@CHAT_API.route("/chat_Ai/<int:doc_id>", methods=["POST"])
def chat_ai(doc_id: int) -> Response:
    """
    Chat with AI using OCR text of a single document.
    Path Param: doc_id
    Body: { "question": str }
    Auth: required
    """
    try:
        # ---- Auth ----
        current_user: Dict[str, Any] = getattr(request, "user", None)
        if not current_user:
            return jsonify({"error": "Unauthorized"}), 401

        user_id: int = current_user["user_id"]
        roles: list[str] = current_user.get("roles", [])

        # ---- Validate body ----
        body: Dict[str, Any] = request.get_json(silent=True) or {}
        question: str = body.get("question")
        if not question:
            return jsonify({"error": "Question is required in request body."}), 400

        # ---- Fetch document ----
        query = DB_SESSION.query(Documents).filter(Documents.id == doc_id)
        if "Admin" not in roles:
            query = query.filter(Documents.created_by == user_id)

        doc: Documents = query.first()
        if not doc:
            return jsonify({"error": "Document not found or access denied"}), 404

        # ---- Call Ollama ----
        try:
            response = ollama.chat(
                model="qwen3:1.7b",
                messages=[
                    {"role": "system", "content": f"You are answering based on this document OCR:\n\n{doc.ocr_text}"},
                    {"role": "user", "content": question},
                ],
            )
            answer: str = response["message"]["content"]

            # ---- Clean answer ----
            if "<think>" in answer and "</think>" in answer:
                start: int = answer.find("</think>") + len("</think>")
                answer = answer[start:].strip()


        except Exception as ai_err:
            logging.error(f"Ollama error: {ai_err}", exc_info=True)
            return jsonify({"error": f"AI Service Unavailable: {ai_err}"}), 502

        # ---- Save chat history ----
        chat_entry = ChatHistory(
            doc_id=doc.id,
            user_id=user_id,
            question=question,
            answer=answer if isinstance(answer, str) else json.dumps(answer),
        )
        DB_SESSION.add(chat_entry)
        DB_SESSION.commit()

        # ---- Response ----
        return jsonify({"answer": answer}), 201

    except Exception as e:
        DB_SESSION.rollback()
        logging.error(f"endpoint: {request.endpoint} - {e}", exc_info=True)
        abort(500)
