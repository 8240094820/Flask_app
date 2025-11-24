import re
import logging
from flask import abort
import ollama


UNIQUE_NUMBER_PATTERNS = {
    "PAN Card": [r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"],          # ABCDE1234F
    "Aadhaar Card": [r"\b\d{4}\s\d{4}\s\d{4}\b", r"\b\d{12}\b"],  # 1234 5678 9012 or 123456789012
    "Driving Licence": [r"\b[A-Z]{2}\d{2}\s?\d{4,11}\b"], # TN01 20110001234
    "Passport": [r"\b[A-Z][0-9]{7}\b"],                  # A1234567
    "Voter ID": [r"\b[A-Z0-9]{10,16}\b"],                # ABC1234567
}

SUPPORTED_CATEGORIES = [
    "PAN Card", "Aadhaar Card", "Driving Licence", "Passport", "Voter ID", "Others"
]


def classify_document_with_local_llm(ocr_text: str) -> str:
    """
    First try regex-based detection, if not found, fallback to LLM classification.
    Returns: category (str)
    """
    try:
        for category, patterns in UNIQUE_NUMBER_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, ocr_text.replace(" ", ""), re.IGNORECASE) \
                        or re.search(pattern, ocr_text, re.IGNORECASE)
                if match:
                    return  category
 
        
        prompt = f"""
You are an expert AI Document Analysis and Classification System.  
Your task is to:
1. Classify the following OCR text into one of these categories: {', '.join(SUPPORTED_CATEGORIES)}  
2. Extract the unique identifier number strictly following the rules.
3. Read the entire text thoroughly
4. Consider the main theme, intent, and primary subject matter
5. Choose the MOST APPROPRIATE single category
6. If uncertain, select the category with the closest match
7. If not able to decide which predefined categories then consider as "Others" category  

### Unique Number Extraction Rules
- PAN Card: [A-Z]{{5}}[0-9]{{4}}[A-Z]
- Aadhaar Card: 12 digits (spaced or continuous)
- Driving Licence: State code + digits (TN01 20110001234)
- Passport: 1 letter + 7 digits (A1234567)
- Voter ID: 10–16 alphanumeric chars  

OCR Text:
'''
{ocr_text}
'''
"""
        response = ollama.chat(
            model="qwen3:1.7b",
            messages=[
                {"role": "system", "content": "You are a strict classifier. Only output category names."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )

        category: str = response["message"]["content"].strip()

        if "<think>" in category and "</think>" in category:
            start = category.find("</think>") + len("</think>")
            category = category[start:].strip()

        if category not in SUPPORTED_CATEGORIES:
            return "Others"

        return category

    except Exception as e:
        logging.error(f"LLM classification failed: {e}", exc_info=True)
        abort(500)
