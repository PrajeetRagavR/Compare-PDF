import pdfplumber
import pandas as pd

class TableExtractor:
    def extract_tables(self, pdf_path: str) -> dict:
        """
        Extracts tables from a PDF document.
        """
        extracted_tables = {}
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                tables = page.extract_tables()
                if tables:
                    extracted_tables[f"page_{i+1}"] = []
                    for table in tables:
                        df = pd.DataFrame(table[1:], columns=table[0])
                        extracted_tables[f"page_{i+1}"].append(df.to_dict('records'))
        return extracted_tables