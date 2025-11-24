import unittest
from application.llm_provider.local_provider import LocalLLM


class TestLocalLLM(unittest.TestCase):

    def setUp(self):
        self.llm = LocalLLM()

    # --- Initialization Tests ---
    def test_default_initialization(self) -> None:
        self.assertEqual(self.llm.url, "http://localhost:11434")
        self.assertTrue(hasattr(self.llm, "model"))
        self.assertIsNotNone(self.llm.llm)

    # --- Method Interface Tests ---
    def test_get_classification_exists(self) -> None:
        self.assertTrue(hasattr(self.llm, "get_classification"))
        self.assertTrue(callable(self.llm.get_classification))
        
    def test_get_classification_return_type(self) -> None:
        result = self.llm.get_classification("")
        self.assertIsInstance(result, dict)
        self.assertIn("category", result)

    # --- Regex Logic Tests ---
    def test_pan_card_regex(self) -> None:
        text = "ABCDE1234F"
        result = self.llm.get_classification(text)
        self.assertEqual(result["category"], "PAN Card")

    def test_aadhaar_card_regex(self) -> None:
        text = "1234 5678 9012"
        result = self.llm.get_classification(text)
        self.assertEqual(result["category"], "Aadhaar Card")

    def test_voter_id_regex(self) -> None:
        text = "ABC1234567"
        result = self.llm.get_classification(text)
        self.assertEqual(result["category"], "Voter ID")

    #- Input Validation Tests ---
    def test_empty_input(self) -> None:
        result = self.llm.get_classification("")
        self.assertIn(result["category"], ["Others", "Aadhaar Card", "PAN Card"])

    def test_none_input(self) -> None:
        result = self.llm.get_classification(None)
        self.assertEqual(result["category"], "Others")
    
    def test_random_gibberish_input(self) -> None:
        result = self.llm.get_classification("@@@ !!! ###")
        self.assertEqual(result["category"], "Others")

    #- Debug testing--
    def test_debug_output(self):
        result = self.llm.get_classification("XYZ1234567")
        self.assertIn("category", result)