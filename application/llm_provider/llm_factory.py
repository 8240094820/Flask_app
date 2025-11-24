from application.llm_provider.base_provider import LLM
from application.llm_provider.local_provider import LocalLLM
from application.llm_provider.gemini_provider import GeminiLLM
from application.conf.config import get_config

CONFIG = get_config()

class LLMFactory:
    @staticmethod
    def get_llm(llm_type: str | None = None) -> LLM:
        provider = (llm_type or CONFIG.LLM_PROVIDER).lower()
        
        if provider == "local_llm":
            return LocalLLM()
        elif provider == "gemini":
            return GeminiLLM()
        else:
            raise ValueError(f"Unsupported LLM type: {provider}")