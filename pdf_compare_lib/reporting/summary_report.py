class SummaryReporter:
    def generate_summary(self, text_diffs: list, table_diffs: dict, semantic_similarity: float) -> str:
        """
        Generates a summary report of the PDF comparison.
        """
        summary = "PDF Comparison Summary:\n\n"

        summary += "Text Differences:\n"
        if text_diffs:
            summary += f"  - Found {len(text_diffs)} lines of text differences.\n"
            # Optionally, add a snippet of differences
            # for diff in text_diffs[:5]:
            #     summary += f"    {diff.strip()}\n"
        else:
            summary += "  - No significant text differences found.\n"

        summary += "\nTable Differences:\n"
        if table_diffs:
            num_table_diffs = sum(len(pages) for pages in table_diffs.values())
            summary += f"  - Found {num_table_diffs} table differences across {len(table_diffs)} pages.\n"
            # Optionally, add details about table differences
        else:
            summary += "  - No significant table differences found.\n"

        summary += "\nSemantic Similarity:\n"
        summary += f"  - Semantic similarity score: {semantic_similarity:.2f} (0.0 = no similarity, 1.0 = identical).\n"
        if semantic_similarity > 0.9:
            summary += "  - The documents are semantically very similar.\n"
        elif semantic_similarity > 0.7:
            summary += "  - The documents show good semantic similarity.\n"
        else:
            summary += "  - The documents have low semantic similarity.\n"

        return summary