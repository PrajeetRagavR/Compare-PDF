from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

class PDFReporter:
    def generate_pdf_report(self, summary: str, output_path: str = 'report.pdf'):
        """
        Generates a PDF report of the comparison.
        """
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph("PDF Comparison Report", styles['h1']))
        story.append(Spacer(1, 0.2 * 100))

        for line in summary.splitlines():
            story.append(Paragraph(line, styles['Normal']))
            story.append(Spacer(1, 0.1 * 100))

        doc.build(story)