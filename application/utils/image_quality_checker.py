# from PIL import Image, ImageStat, ImageFilter
# from typing import Tuple


# def check_image_quality(image_path: str) -> Tuple[bool, str]:
#     """
#     Check the quality of an image based on blurriness and brightness.
    
#     Args:
#         image_path (str): Path to the image file.
#     """
#     try:
#         img: Image = Image.open(image_path).convert("L")  # grayscale
#     except Exception:
#         return False, "Invalid or unreadable image file."

#     # 1. Check sharpness using edge detection (variance of Laplacian equivalent)
#     edges = img.filter(ImageFilter.FIND_EDGES)
#     sharpness: float = ImageStat.Stat(edges).var[0]

#     # 2. Check brightness
#     brightness: float = ImageStat.Stat(img).mean[0]

#     # --- Tuned QC Thresholds ---
#     MIN_SHARPNESS_STRICT = 80      # below this → fail (blurry)
#     MIN_SHARPNESS_OK = 100         # between 80–100 → borderline but acceptable
#     MIN_BRIGHTNESS = 50            # too dark below this
#     MAX_BRIGHTNESS = 245           # too bright above this

#     # --- Apply checks ---
#     # ❶ Sharpness checks
#     if sharpness < MIN_SHARPNESS_STRICT:
#         return False, f"Image is blurry or unclear (sharpness={sharpness:.1f}). Please upload a clearer copy."

#     elif MIN_SHARPNESS_STRICT <= sharpness < MIN_SHARPNESS_OK:
#         # borderline zone → accept but note it
#         return True, f"Image is slightly low in clarity (sharpness={sharpness:.1f}) but still understandable."

#     # ❷ Brightness checks
#     if brightness < MIN_BRIGHTNESS:
#         return False, f"Image is too dark (brightness={brightness:.1f}). Not understandable."

#     if brightness > MAX_BRIGHTNESS:
#         return False, f"Image is too bright (brightness={brightness:.1f}). Please upload a properly lit image."

#     # ❸ If everything’s fine
#     return True, f"Image quality is clear and legible (sharpness={sharpness:.1f}, brightness={brightness:.1f})."


from application.utils.file_validators import check_text_legibility
from PIL import Image, ImageStat, ImageFilter
from typing import Tuple
from pdf2image import convert_from_path
import os

def check_image_quality(image_path: str) -> Tuple[bool, str]:
# --- Detect file type ---
    ext = os.path.splitext(image_path)[1].lower()

    try:
        if ext == ".pdf":
            # Convert first page of PDF to image (Poppler required)
            pages = convert_from_path(image_path, dpi=200)
            if not pages:
                return False, "PDF file is empty or unreadable."
            img: Image = pages[0]  # take first page
        else:
            # Open as image
            img: Image = Image.open(image_path)

    except Exception as e:
        return False, f"Invalid image file: {e}"

     # --- Resolution Check ---
    width, height = img.size
    if width < 1000 or height < 700:
        return False, f"Image resolution too low ({width}x{height}). Minimum required is 1000x700."

    # --- Sharpness Check ---
    gray = img.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    sharpness: float = ImageStat.Stat(edges).var[0]
    if sharpness < 80 :
        return False, f"Document appears blurry or unclear (sharpness={sharpness:.1f})."

    # --- Brightness Check ---
    brightness: float = ImageStat.Stat(gray).mean[0]
    if brightness < 60:
        return False, f"Image is too dark (brightness={brightness:.1f})."
    if brightness > 220:
        return False, f"Image is too bright (brightness={brightness:.1f})."

    # --- Contrast Check ---
    contrast: float = ImageStat.Stat(gray).stddev[0]
    if contrast < 20:
        return False, f"Document has low contrast (contrast={contrast:.1f}). Appears faded or xeroxed."

    # -- Character/ Letter/ Unnecessary Noise Check ---
    ok, msg = check_text_legibility(img)
    if not ok:
        return False, msg

    # --- Pass ---
    return True, "Document quality is clear and legible."












# from PIL import Image, ImageStat, ImageFilter
# from typing import Tuple

# def check_image_quality(image_path: str) -> Tuple[bool, str]:
#     """
#     Checks if the document image is clear and legible based on resolution (DPI).
#     For general document imaging, at least 300 DPI is recommended.
#     """

#     try:
#         img: Image = Image.open(image_path).convert("L")  # grayscale
#     except Exception:
#         return False, "Invalid or unreadable image file."

#     width, height = img.size
#     dpi = img.info.get("dpi", (72, 72))
#     x_dpi, y_dpi = dpi

#     # Brightness (mean pixel value in grayscale)
#     brightness = ImageStat.Stat(img).mean[0]

#     # Thresholds
#     MIN_DPI = 300
#     MIN_RESOLUTION = (1024, 768)
#     MIN_BRIGHTNESS = 80   # darker than this = too dark
#     MAX_BRIGHTNESS = 240  # above this = too bright

#     # --- Resolution check ---
#     if (width < MIN_RESOLUTION[0]) or (height < MIN_RESOLUTION[1]):
#         return False, f"Image resolution too low ({width}x{height}). Please upload clearer scan."

#     # --- DPI check ---
#     if x_dpi < MIN_DPI and y_dpi < MIN_DPI:
#         return False, f"Low DPI ({x_dpi}x{y_dpi}). Upload scanned image (min 300 DPI)."

#     # --- Brightness check ---
#     if brightness < MIN_BRIGHTNESS:
#         return False, f"Image is too dark (brightness={brightness:.1f}). Not readable or legible."

#     if brightness > MAX_BRIGHTNESS:
#         return False, f"Image is overexposed (brightness={brightness:.1f}). Too bright."

#     return True, (
#         f"Image is clear and legible "
#         f"({width}x{height}px, brightness={brightness:.1f}, approx {x_dpi} DPI)."
#     )





# from PIL import Image, ImageStat, ImageFilter
# from typing import Tuple


# def check_image_quality(image_path: str) -> Tuple[bool, str]:
#     """
#     Check if document image is clear, readable, and not cropped or half-visible.
#     Works for color, grayscale, or xerox documents.
#     """

#     # --- Step 1: Load image (retain color) ---
#     try:
#         img = Image.open(image_path)
#     except Exception:
#         return False, "Invalid or unreadable image file."

#     width, height = img.size

#     # --- Step 2: Color check ---
#     # Convert to RGB (if not already)
#     img = img.convert("RGB")
#     stat = ImageStat.Stat(img)

#     # Check color variance — if all RGB channels have nearly same mean → grayscale
#     mean_r, mean_g, mean_b = stat.mean
#     color_diff = max(abs(mean_r - mean_g), abs(mean_g - mean_b), abs(mean_r - mean_b))

#     # If the difference between channels is too small, it's essentially black & white
#     if color_diff < 2.0:
#         return False, "Please upload a color document. Black and white or grayscale images are not accepted."

#     # --- Step 3: Sharpness (clarity) ---
#     edges = img.filter(ImageFilter.FIND_EDGES)
#     sharpness = ImageStat.Stat(edges).var[0]

#     # --- Step 4: Brightness and Contrast ---
#     brightness = sum(stat.mean) / len(stat.mean)  # overall brightness (average of RGB)
#     contrast = sum(stat.stddev) / len(stat.stddev)  # overall contrast

#     # --- Step 5: Thresholds ---
#     MIN_SHARPNESS = 100.0
#     MIN_CONTRAST = 25.0
#     MIN_BRIGHTNESS = 60.0
#     MAX_BRIGHTNESS = 245.0
#     MIN_WIDTH = 1024
#     MIN_HEIGHT = 768

#     # --- Step 6: Quality checks ---
#     if sharpness < MIN_SHARPNESS:
#         return False, f"Document is blurry or hazy (sharpness={sharpness:.1f}). Please upload a clearer image."

#     if contrast < MIN_CONTRAST:
#         return False, f"Document contrast too low (contrast={contrast:.1f}). Text looks faded or unclear."

#     if brightness < MIN_BRIGHTNESS:
#         return False, f"Image is too dark (brightness={brightness:.1f}). Not clearly visible."

#     if brightness > MAX_BRIGHTNESS:
#         return False, f"Image is too bright (brightness={brightness:.1f}). Some details may be lost."

#     if width < MIN_WIDTH or height < MIN_HEIGHT:
#         return False, f"Image resolution too low ({width}x{height}). Please upload a higher-quality scan."

#     # --- Step 7: Pass result ---
#     return True, (
#         f"Document is color, clear, and legible "
#         f"(sharpness={sharpness:.1f}, contrast={contrast:.1f}, brightness={brightness:.1f}, resolution={width}x{height})."
#     )