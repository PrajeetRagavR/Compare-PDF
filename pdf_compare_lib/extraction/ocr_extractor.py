import pytesseract
from PIL import Image
import fitz  # PyMuPDF

class OCRExtractor:
    def extract_text_from_pdf_with_ocr(self, pdf_path: str) -> str:
        """
        Extracts text from a PDF document using OCR (Tesseract).
        """
        full_text = []
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = pytesseract.image_to_string(img)
                full_text.append(text)
            doc.close()
        except Exception as e:
            print(f"Error during OCR extraction: {e}")
        return "\n".join(full_text)