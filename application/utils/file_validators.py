import os
from werkzeug.datastructures import FileStorage
from PyPDF2 import PdfReader
from application.conf.config import SUPPORTED_FILE_FORMATS, MAX_FILE_SIZE_MB, MAX_PDF_PAGES
from PIL import Image, ImageStat
from pdf2image import convert_from_path
import easyocr
from typing import *

def validate_file_format(filename: str) -> None:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext not in {fmt.lower() for fmt in SUPPORTED_FILE_FORMATS}:
        raise ValueError(f"Unsupported file format: {ext}. Allowed: {', '.join(SUPPORTED_FILE_FORMATS)}")

def validate_file_size(file: FileStorage) -> None:
    file.seek(0, os.SEEK_END)
    size_mb = file.tell() / (1024 * 1024)      # 1024 byte -> 1KB   1024 KB -> 1MB
    file.seek(0)  # Reset cursor
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(f"File size {size_mb:.2f}MB exceeds {MAX_FILE_SIZE_MB}MB limit.")

def validate_pdf_page_count(file: FileStorage) -> None:
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        file.seek(0)  # Ensure we start at the beginning
        reader = PdfReader(file.stream)
        num_pages = len(reader.pages)
        file.seek(0)  # Reset cursor for next use
        if num_pages > MAX_PDF_PAGES:
            raise ValueError(f"PDF has {num_pages} pages, exceeds max {MAX_PDF_PAGES}.")


def validate_file_RGB_image(file: FileStorage) -> None:
    """
    Validates that the uploaded file (image or PDF):
      1. Is valid and readable.
      2. Is in RGB color mode.
      3. Is visually color (not xerox or grayscale).
    For PDFs: checks all pages.
    Raises:
        ValueError: If the file fails validation.
    """
    temp_path = None

    try:
        # --- Detect extension ---
        ext = file.filename.rsplit(".", 1)[-1].lower()

        # --- Save temporarily (pdf2image requires a path) ---
        temp_path: str = f"/tmp/{os.getpid()}_{file.filename}"
        os.makedirs("/tmp", exist_ok=True)
        file.save(temp_path)

        # --- Handle PDFs separately ---
        if ext == "pdf":
            try:
                pages: list[Image] = convert_from_path(temp_path, dpi=200)
                if not pages:
                    raise ValueError("PDF file is empty or unreadable.")

                # Check all pages for color quality
                for i, page in enumerate(pages, start=1):
                    if page.mode not in ("RGB", "RGBA"):
                        raise ValueError(f"Page {i}: not in RGB mode (found {page.mode}).")

                    thumb = page.copy()
                    thumb.thumbnail((400, 400))

                    r, g, b = thumb.split()
                    mean_r: float = ImageStat.Stat(r).mean[0]
                    mean_g: float = ImageStat.Stat(g).mean[0]
                    mean_b: float = ImageStat.Stat(b).mean[0]

                    color_diff: float = max(abs(mean_r - mean_g), abs(mean_g - mean_b), abs(mean_r - mean_b))
                    gray: Image = thumb.convert("L")
                    color_strength: float = ImageStat.Stat(gray).stddev[0]

                    COLOR_DIFF_THRESHOLD: float = 7.0
                    COLOR_STRENGTH_MIN: float = 10.0

                    if color_diff < COLOR_DIFF_THRESHOLD or color_strength < COLOR_STRENGTH_MIN:
                        raise ValueError(
                            f"Page {i} appears xerox or black & white "
                        )

                return  

            except Exception as e:
                raise ValueError(f"Unable to process PDF: {e}")

        # --- Handle image files ---
        img = Image.open(temp_path)

        if img.mode not in ("RGB", "RGBA"):
            raise ValueError(f"Image is not in RGB mode (found {img.mode}). Please upload a color image.")

        thumb: Image = img.copy()
        thumb.thumbnail((400, 400))

        r, g, b = thumb.split()
        mean_r: float = ImageStat.Stat(r).mean[0]
        mean_g: float = ImageStat.Stat(g).mean[0]
        mean_b: float = ImageStat.Stat(b).mean[0]

        color_diff: float = max(abs(mean_r - mean_g), abs(mean_g - mean_b), abs(mean_r - mean_b))
        gray: Image = thumb.convert("L")
        color_strength = ImageStat.Stat(gray).stddev[0]

        COLOR_DIFF_THRESHOLD = 5.0
        COLOR_STRENGTH_MIN = 10.0

        if color_diff < COLOR_DIFF_THRESHOLD or color_strength < COLOR_STRENGTH_MIN:
            raise ValueError(
                f"Detected xerox or black & white document "
                f"Please upload a color document."
            )

    except Exception as e:
        raise ValueError(f"Invalid image file: {e}")

    finally:
        file.seek(0)
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass





reader = easyocr.Reader(['en'], gpu=False)

def check_text_legibility(img: Image) -> Tuple[bool, str]:
    """
    Check if the text in the image is readable and complete.
    Returns (status, message)
    """
    # Convert to bytes for OCR
    import io
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    
    results = reader.readtext(buf.getvalue(), detail=0)

    # --- If OCR found no text ---
    if not results:
        return False, "No readable text detected in document."

    # --- If OCR found very few characters ---
    total_chars = sum(len(r.strip()) for r in results)
    if total_chars < 10:  # tweakable threshold
        return False, f"Text appears incomplete or too faint (only {total_chars} chars detected)."

    # --- If OCR found text but with many blanks ---
    avg_word_len = sum(len(w) for w in results) / len(results)
    if avg_word_len < 3:
        return False, "Text appears broken or partially erased."

    return True, "Text content is readable and properly visible."

