from jinja2 import Environment, FileSystemLoader
import os

class HTMLReporter:
    def __init__(self, template_dir: str = 'templates'):
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate_html_report(self, text_diffs: list, table_diffs: dict, semantic_similarity: float, output_path: str = 'report.html'):
        """
        Generates an HTML report of the PDF comparison.
        """
        template = self.env.get_template('report_template.html')
        
        # Prepare data for rendering
        report_data = {
            'text_diffs': text_diffs,
            'table_diffs': table_diffs,
            'semantic_similarity': semantic_similarity
        }

        output_html = template.render(report_data)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_html)