import re
from typing import Dict
from flask import json
import ollama
from application.conf.config import get_config
from application.llm_provider.base_provider import LLM


CONFIG = get_config()
# --- Local LLM ---
class LocalLLM(LLM):
    def __init__(self, url: str = None, port: int = None, password: str = None):
        self.llm = ollama
        self.url = url or "http://localhost:11434"
        self.model = CONFIG.LLM_MODEL

    def get_classification(self, ocr_text: str) -> Dict[str, str]:
        """
        Classify document into predefined categories using regex or LLM fallback.
        """
        UNIQUE_NUMBER_PATTERNS = {
            "PAN Card": [r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"],
            "Aadhaar Card": [r"\b\d{4}\s\d{4}\s\d{4}\b", r"\b\d{12}\b"],
            "Driving Licence": [r"\b[A-Z]{2}\d{2}\s?\d{4,11}\b"],
            "Passport": [r"\b[A-Z][0-9]{7}\b"],
            "Voter ID": [r"\b[A-Z]{3}\d{7}\b"],
        }

        try:
            for category, patterns in UNIQUE_NUMBER_PATTERNS.items():
                for pattern in patterns:
                    match = re.search(pattern, ocr_text.replace(" ", ""), re.IGNORECASE) \
                            or re.search(pattern, ocr_text, re.IGNORECASE)
                    if match:
                        return {"category": category}
            prompt = f"""
You are an expert content categorization assistant. 
1. Classify the following OCR text into one of these categories : {', '.join(CONFIG.CATEGORIES)}
    Classification Guidelines:
        - Read the entire text thoroughly
        - Consider the main theme, intent, and primary subject matter
        - Choose the MOST APPROPRIATE single category
        - If uncertain, select the category with the closest match
        - If not able to decide which predefined categories then consider as "Others" category
    
    OCR Text:
    '''
    {ocr_text}
    '''

    ### Output JSON format Example
    {{
    "category": "PAN Card"
    }}
"""

            response = self.llm.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a strict classifier that outputs JSON only."},
                    {"role": "user", "content": prompt}
                ]
            )

            raw_output = response["message"]["content"].strip()
            print(f"Raw LLM Output: >>>{raw_output}<<<")
            start = raw_output.find("{")
            end = raw_output.rfind("}")
            if start != -1 and end != -1:
                json_str = raw_output[start:end+1]
                result = json.loads(json_str)
                category = result.get("category", "Others").strip()
            else:
                category = "Others"

            # Normalize comparison
            normalized_categories = [c.lower().strip() for c in CONFIG.CATEGORIES]
            if category.lower() not in normalized_categories:
                category = "Others"

            return {"category": category}
        except Exception as e:
            print(f"Error in Local_llm classification: {e}")
            return {"category": "Others"}