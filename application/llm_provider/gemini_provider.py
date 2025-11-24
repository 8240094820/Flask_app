from typing import Dict
from flask import json
import google.generativeai as genai
from application.conf.config import get_config
from application.llm_provider.base_provider import LLM

CONFIG = get_config()
class GeminiLLM(LLM):
    def __init__(self, url: str = None, port: int = None, password: str = None):
        self.url = url or "https://api.gemini.ai/v1"
        self.model = genai.GenerativeModel(CONFIG.LLM_MODEL)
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