from ..utils.preprocessing import extract_text_from_pdf

class TextExtractor:
    def extract_text(self, pdf_path: str) -> str:
        """
        Extracts text from a PDF document.
        """
        return extract_text_from_pdf(pdf_path)