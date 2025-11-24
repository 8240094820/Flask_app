import unittest
from application.llm_provider.llm_factory import LLMFactory
from application.llm_provider.local_provider import LocalLLM
from application.llm_provider.gemini_provider import GeminiLLM

class TestLLMFactory(unittest.TestCase):

    def test_factory_returns_local_llm(self) -> None:
        llm: LLM = LLMFactory.get_llm("local_llm")
        self.assertIsInstance(llm, LocalLLM)

    def test_factory_returns_gemini_llm(self) -> None:
        llm: LLM = LLMFactory.get_llm("gemini")
        self.assertIsInstance(llm, GeminiLLM)

    def test_factory_invalid_provider(self) -> None:
        with self.assertRaises(ValueError):
            LLMFactory.get_llm("invalid_type")

