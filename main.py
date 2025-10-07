from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from typing import List
import os
import shutil
import uuid

from pdf_compare_lib.utils.preprocessing import extract_text_from_pdf
from pdf_compare_lib.utils.chunking import chunk_text
from pdf_compare_lib.utils.logger import setup_logger

from pdf_compare_lib.extraction.text_extractor import TextExtractor
from pdf_compare_lib.extraction.table_extractor import TableExtractor
from pdf_compare_lib.extraction.ocr_extractor import OCRExtractor

from pdf_compare_lib.comparison.text_diff import TextDiffer
from pdf_compare_lib.comparison.table_diff import TableDiffer
from pdf_compare_lib.comparison.semantic_diff import SemanticDiffer

from pdf_compare_lib.reporting.summary_report import SummaryReporter
from pdf_compare_lib.reporting.html_report import HTMLReporter
from pdf_compare_lib.reporting.pdf_report import PDFReporter

app = FastAPI()
logger = setup_logger(name="pdf_comparison_api", log_file="pdf_comparison.log")

UPLOAD_DIR = "./uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.post("/compare-pdfs/")
async def compare_pdfs(
    pdf1: UploadFile = File(...),
    pdf2: UploadFile = File(...),
    enable_ocr: bool = False,
    no_semantic: bool = False
):
    file1_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.pdf")
    file2_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.pdf")

    try:
        with open(file1_path, "wb") as buffer:
            shutil.copyfileobj(pdf1.file, buffer)
        with open(file2_path, "wb") as buffer:
            shutil.copyfileobj(pdf2.file, buffer)

        text_extractor = TextExtractor()
        table_extractor = TableExtractor()
        text_differ = TextDiffer()
        table_differ = TableDiffer()
        summary_reporter = SummaryReporter()
        html_reporter = HTMLReporter(template_dir='templates')
        pdf_reporter = PDFReporter()

        # Extract text
        text1 = text_extractor.extract_text(file1_path)
        text2 = text_extractor.extract_text(file2_path)

        if not text1 and enable_ocr:
            logger.warning(f"No text extracted from {pdf1.filename}. Attempting OCR.")
            ocr_extractor = OCRExtractor()
            text1 = ocr_extractor.extract_text_from_pdf_with_ocr(file1_path)
        
        if not text2 and enable_ocr:
            logger.warning(f"No text extracted from {pdf2.filename}. Attempting OCR.")
            ocr_extractor = OCRExtractor()
            text2 = ocr_extractor.extract_text_from_pdf_with_ocr(file2_path)

        # Chunk texts for semantic comparison (if enabled)
        chunked_text1 = chunk_text(text1) if text1 else []
        chunked_text2 = chunk_text(text2) if text2 else []

        # Extract tables
        tables1 = table_extractor.extract_tables(file1_path)
        tables2 = table_extractor.extract_tables(file2_path)

        # Compare texts
        text_diffs = text_differ.compare_texts(text1, text2)
        logger.info(f"Text differences found: {len(text_diffs)} lines.")

        # Compare tables
        table_diffs = table_differ.compare_tables(tables1, tables2)
        logger.info(f"Table differences found: {len(table_diffs)} pages with differences.")

        # Semantic comparison
        semantic_similarity = 0.0
        if not no_semantic:
            semantic_differ = SemanticDiffer()
            semantic_similarity = semantic_differ.compare_semantic_similarity(text1, text2)
            logger.info(f"Semantic similarity: {semantic_similarity:.2f}")

        # Generate reports
        summary = summary_reporter.generate_summary(text_diffs, table_diffs, semantic_similarity)
        logger.info("\n" + summary)

        report_name = f"comparison_report_{uuid.uuid4()}"
        html_output_path = os.path.join(UPLOAD_DIR, f"{report_name}.html")
        pdf_output_path = os.path.join(UPLOAD_DIR, f"{report_name}.pdf")

        html_reporter.generate_html_report(text_diffs, table_diffs, semantic_similarity, html_output_path)
        logger.info(f"HTML report generated at {html_output_path}")

        pdf_reporter.generate_pdf_report(summary, pdf_output_path)
        logger.info(f"PDF report generated at {pdf_output_path}")

        return {
            "message": "PDF comparison completed successfully",
            "html_report": f"/{UPLOAD_DIR}/{report_name}.html",
            "pdf_report": f"/{UPLOAD_DIR}/{report_name}.pdf",
            "summary": summary
        }

    except Exception as e:
        logger.error(f"Error during PDF comparison: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(file1_path):
            os.remove(file1_path)
        if os.path.exists(file2_path):
            os.remove(file2_path)

@app.get("/")
async def read_root():
    return {"message": "Welcome to the PDF Comparison API. Use /compare-pdfs/ to compare documents."}

@app.get("/uploads/{filename}")
async def serve_report(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not found")
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)