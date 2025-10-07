import pdfplumber
import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a PDF file, handling both searchable and scanned PDFs.
    """
    text = ""
    try:
        # Try extracting text with pdfplumber (good for searchable PDFs)
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"pdfplumber failed: {e}. Trying PyMuPDF...")
        # Fallback to PyMuPDF for scanned PDFs or if pdfplumber fails
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text += page.get_text() + "\n"
            doc.close()
        except Exception as e:
            print(f"PyMuPDF also failed: {e}")
            return None
    return text