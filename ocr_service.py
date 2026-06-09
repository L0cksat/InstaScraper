from pathlib import Path
from PIL import Image
import pytesseract
import shutil

pytesseract_cmd = shutil.which("tesseract")
if pytesseract_cmd is not None:
    pytesseract.pytesseract.tesseract_cmd = pytesseract_cmd
else:
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


'''
Extract and clean text from an image using Tesseract OCR.
Opens the image, runs OCR, strips empty lines, and returns the cleaned text.
'''

def extract_text_from_image(image_path, lang="spa+eng"):
    try:  
        image_path = Path(image_path)

        image = Image.open(image_path)
        text = pytesseract.image_to_string(image, lang=lang)
        cleaned_lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = "\n".join(cleaned_lines)

        return cleaned_text
    except Exception as e:
        print(f"Error processing OCR in {image_path}: {e}")
        return ""