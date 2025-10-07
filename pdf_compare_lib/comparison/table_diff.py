import pandas as pd

class TableDiffer:
    def compare_tables(self, tables1: dict, tables2: dict) -> dict:
        """
        Compares two sets of extracted tables and returns their differences.
        """
        differences = {}

        all_pages = sorted(list(set(tables1.keys()) | set(tables2.keys())))

        for page_key in all_pages:
            page_diffs = []
            page_tables1 = tables1.get(page_key, [])
            page_tables2 = tables2.get(page_key, [])

            max_tables = max(len(page_tables1), len(page_tables2))

            for i in range(max_tables):
                table_diff = {}
                df1 = pd.DataFrame(page_tables1[i]) if i < len(page_tables1) else pd.DataFrame()
                df2 = pd.DataFrame(page_tables2[i]) if i < len(page_tables2) else pd.DataFrame()

                if df1.empty and not df2.empty:
                    table_diff["status"] = "added"
                    table_diff["table"] = df2.to_dict('records')
                elif not df1.empty and df2.empty:
                    table_diff["status"] = "removed"
                    table_diff["table"] = df1.to_dict('records')
                elif not df1.empty and not df2.empty:
                    if not df1.equals(df2):
                        table_diff["status"] = "modified"
                        # For simplicity, just store both tables if modified
                        table_diff["original_table"] = df1.to_dict('records')
                        table_diff["revised_table"] = df2.to_dict('records')
                    else:
                        table_diff["status"] = "unchanged"
                
                if table_diff: # Only add if there's a difference or it's unchanged
                    page_diffs.append({f"table_{i+1}": table_diff})
            
            if page_diffs:
                differences[page_key] = page_diffs

        return differences