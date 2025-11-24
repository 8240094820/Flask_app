import unittest
from unittest.mock import MagicMock
from application.llm_provider.gemini_provider import GeminiLLM

class TestGeminiLLM(unittest.TestCase):

    def setUp(self):
        self.llm = GeminiLLM()

    # --- Initialization Tests ---
    def test_default_initialization(self) -> None:
        self.assertEqual(self.llm.url, "https://api.gemini.ai/v1")
        self.assertTrue(hasattr(self.llm, "model"))
        self.assertIsNotNone(self.llm.llm)

    # --- Method Interface Tests ---
    def test_get_classification_exists(self) -> None:
        self.assertTrue(hasattr(self.llm, "get_classification"))
        self.assertTrue(callable(self.llm.get_classification))
    
    # --- Logic & JSON Testing  ---
    def test_pan_card_regex(self) -> None:
        sample_output = '{"category": "Pan Card"}'
        self.llm.model.generate_content = lambda prompt: type("Response", (), {"text": sample_output})
        result = self.llm.get_classification("ABCDE1234F")
        self.assertEqual(result["category"], "Pan Card")

     # --Input Validation ---
    def test_empty_input_returns_others(self):
        """Handle empty OCR text input."""
        self.llm.model.generate_content = lambda prompt: type("Response", (), {"text": "{}"})
        result = self.llm.get_classification("")
        self.assertEqual(result["category"], "Others")

    def test_none_input_returns_others(self):
        """Handle None input as string."""
        self.llm.model.generate_content = lambda prompt: type("Response", (), {"text": "{}"})
        result = self.llm.get_classification(str(None))
        self.assertEqual(result["category"], "Others")

    # --- Debug Testing ---
    def test_debug_output_prints(self):
        """Ensure debug print works and no crash."""
        self.llm.model.generate_content = lambda prompt: type("Response", (), {"text": '{"category": "Voter ID"}'})
        result = self.llm.get_classification("XYZ1234567")
        self.assertIn("category", result)