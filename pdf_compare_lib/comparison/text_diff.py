import difflib

class TextDiffer:
    def compare_texts(self, text1: str, text2: str) -> list[str]:
        """
        Compares two texts and returns a list of differences.
        """
        diff = difflib.unified_diff(text1.splitlines(keepends=True), 
                                    text2.splitlines(keepends=True), 
                                    fromfile='original', 
                                    tofile='revised')
        return list(diff)