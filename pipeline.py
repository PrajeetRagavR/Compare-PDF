import argparse
import os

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

def main():
    parser = argparse.ArgumentParser(description="Compare two PDF documents.")
    parser.add_argument("pdf1", help="Path to the first PDF file.")
    parser.add_argument("pdf2", help="Path to the second PDF file.")
    parser.add_argument("--output", default="report", help="Output file name prefix (e.g., 'report' for report.html, report.pdf).")
    parser.add_argument("--enable-ocr", action="store_true", help="Enable OCR for text extraction if standard extraction fails.")
    parser.add_argument("--no-semantic", action="store_true", help="Disable semantic comparison.")

    args = parser.parse_args()

    logger = setup_logger()
    logger.info(f"Starting PDF comparison for {args.pdf1} and {args.pdf2}")

    text_extractor = TextExtractor()
    table_extractor = TableExtractor()
    text_differ = TextDiffer()
    table_differ = TableDiffer()
    summary_reporter = SummaryReporter()
    html_reporter = HTMLReporter(template_dir='templates')
    pdf_reporter = PDFReporter()

    # Extract text
    text1 = text_extractor.extract_text(args.pdf1)
    text2 = text_extractor.extract_text(args.pdf2)

    if not text1 and args.enable_ocr:
        logger.warning(f"No text extracted from {args.pdf1}. Attempting OCR.")
        ocr_extractor = OCRExtractor()
        text1 = ocr_extractor.extract_text_from_pdf_with_ocr(args.pdf1)
    
    if not text2 and args.enable_ocr:
        logger.warning(f"No text extracted from {args.pdf2}. Attempting OCR.")
        ocr_extractor = OCRExtractor()
        text2 = ocr_extractor.extract_text_from_pdf_with_ocr(args.pdf2)

    # Chunk texts for semantic comparison (if enabled)
    chunked_text1 = chunk_text(text1) if text1 else []
    chunked_text2 = chunk_text(text2) if text2 else []

    # Extract tables
    tables1 = table_extractor.extract_tables(args.pdf1)
    tables2 = table_extractor.extract_tables(args.pdf2)

    # Compare texts
    text_diffs = text_differ.compare_texts(text1, text2)
    logger.info(f"Text differences found: {len(text_diffs)} lines.")

    # Compare tables
    table_diffs = table_differ.compare_tables(tables1, tables2)
    logger.info(f"Table differences found: {len(table_diffs)} pages with differences.")

    # Semantic comparison
    semantic_similarity = 0.0
    if not args.no_semantic:
        semantic_differ = SemanticDiffer()
        # For simplicity, comparing the full text. Can be extended to chunk-wise comparison.
        semantic_similarity = semantic_differ.compare_semantic_similarity(text1, text2)
        logger.info(f"Semantic similarity: {semantic_similarity:.2f}")

    # Generate reports
    summary = summary_reporter.generate_summary(text_diffs, table_diffs, semantic_similarity)
    logger.info("\n" + summary)

    html_output_path = f"{args.output}.html"
    html_reporter.generate_html_report(text_diffs, table_diffs, semantic_similarity, html_output_path)
    logger.info(f"HTML report generated at {html_output_path}")

    pdf_output_path = f"{args.output}.pdf"
    pdf_reporter.generate_pdf_report(summary, pdf_output_path)
    logger.info(f"PDF report generated at {pdf_output_path}")

    logger.info("PDF comparison completed.")

if __name__ == "__main__":
    main()