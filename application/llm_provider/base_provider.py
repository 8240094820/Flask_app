from abc import ABC, abstractmethod
from typing import Dict

# --- Abstract LLM class ---
class LLM(ABC):
    @abstractmethod
    def __init__(self, url: str = None, port: int = None, password: str = None):
        pass

    @abstractmethod
    def get_classification(self, ocr_text: str) -> Dict[str, str] :
        pass