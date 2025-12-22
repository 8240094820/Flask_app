import os
from typing import List

SUPPORTED_FILE_FORMATS: List[str] = os.getenv("SUPPORTED_FILE_FORMATS", "pdf,jpg,jpeg,png").lower().split(",")
MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "5"))
MAX_PDF_PAGES: int = int(os.getenv("MAX_PDF_PAGES", "10"))

class Config:
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "any-random-secret")
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('DATABASE_URI', 'sqlite:///test.db')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = os.getenv('SQLALCHEMY_TRACK_MODIFICATIONS')
    JWT_PRIVATE_KEY_PATH: str = os.path.join(os.getcwd(), 'application', 'conf', 'private.pem')
    JWT_PUBLIC_KEY_PATH: str = os.path.join(os.getcwd(), 'application', 'conf', 'public.pem')
    AUTH_TOKEN_EXPIRY_TIME_IN_SEC: int = int(os.getenv('AUTH_TOKEN_EXPIRY_TIME_IN_SEC', 1800))
    BASE_URI: str = '/api/v1'
    CORS_DOMAINS: List[str] = ["*"]
    DEBUG: bool = os.getenv('DEBUG') == '1'
    MEDIA_UPLOAD_FOLDER: str = os.getenv("MEDIA_UPLOAD_FOLDER", "./media")
    DOCUMENT_UPLOAD_SUBFOLDER: str = os.getenv("DOCUMENT_UPLOAD_SUBFOLDER", "./uploads")
    V_TRANS_UPLOAD_SUBFOLDER: str = os.getenv("V_TRANS_UPLOAD_SUBFOLDER", "./v_trans_uploads")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    CATEGORIES: List[str] = os.getenv("CATEGORIES", "PAN Card,Aadhaar Card,Driving Licence,Passport,Voter ID").lower().split(",")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "local_llm").lower()
    LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen3:1.7b")

    SMTP_EMAIL: str = os.getenv("SMTP_EMAIL")
    SMTP_APP_PASSWORD: str = os.getenv("SMTP_APP_PASSWORD")
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587

    RATE_LIMIT_STORAGE_URI: str = os.getenv("RATE_LIMIT_STORAGE_URI", "redis://localhost:6379/0")
    RATE_LIMITS: str = os.getenv("RATE_LIMITS", "60 per minute;100 per hour").split(";")
    ENDPOINT_RATE_LIMITS: dict[str, str] = {
        "login": os.getenv("LOGIN_RATE_LIMIT", "5 per minute"),
        "upload_document": os.getenv("UPLOAD_DOCUMENT_RATE_LIMIT", "10 per minute")
    }

def get_config() -> Config:
    return Config()
