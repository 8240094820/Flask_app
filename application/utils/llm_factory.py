from abc import ABC, abstractmethod
import re
from typing import Dict
from flask import abort, json
from traitlets import Any
from application.conf.config import get_config
import ollama
import google.generativeai as genai


CONFIG = get_config()
# --- Abstract LLM class ---
class LLM(ABC):
    @abstractmethod
    def __init__(self, url: str = None, port: int = None, password: str = None):
        pass

    @abstractmethod
    def get_classification(self, ocr_text: str) :
        pass


# --- Local LLM ---
class LocalLLM(LLM):
    def __init__(self, url: str = None, port: int = None, password: str = None):
        self.llm = ollama
        self.url = url or "http://localhost:11434"
        self.model = "qwen3:1.7b"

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
        

# --- Gemini LLM ---
class Gemini(LLM):
    def __init__(self, url: str = None, port: int = None, password: str = None):
        self.url = url or "https://api.gemini.ai/v1"
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        genai.configure(api_key=CONFIG.GEMINI_API_KEY)
        self.llm = genai

        

    def get_classification(self, ocr_text: str) -> Dict[str, str]:
        try:
            prompt = f"""
    You are an expert AI Document Analysis and Classification System.  
    Your task is to:
    1. Classify the following OCR text into one of these categories : {', '.join(CONFIG.CATEGORIES)}
    Classification Guidelines:
        - Read the entire text thoroughly
        - Consider the main theme, intent, and primary subject matter
        - Choose the MOST APPROPRIATE single category
        - If uncertain, select the category with the closest match
        - If not able to decide which predefined categories then consider as "Others" category
        - Output category first character should be uppercase like- Pan Card, Aadhar Card, etc.
    
    OCR Text:
    '''
    {ocr_text}
    '''

    ### Output JSON format Example
    {{
    "category": "Pan Card"
    }}
    """

            response = self.model.generate_content(prompt)
            raw_output =  response.text.strip()
            print(f"Raw LLM Output: >>>{raw_output}<<<")
            start = raw_output.find("{")
            end = raw_output.rfind("}")
            if start != -1 and end != -1:
                json_str = raw_output[start:end+1]
                result = json.loads(json_str)
                category = result.get("category", "Others").strip()
            else:
                category = "Others"
            return {"category": category}
        except Exception as e:
            print(f"Error in Gemini classification: {e}")
            return {"category": "Others"}

# --- Factory ---
class LLMFactory:
    @staticmethod
    def get_llm(llm_type: str) -> LLM:
        llm_type = llm_type.lower()
        if llm_type == "local_llm":
            return LocalLLM()
        elif llm_type == "gemini":
            return Gemini()
        else:
            raise ValueError(f"Unsupported LLM type: {llm_type}")


