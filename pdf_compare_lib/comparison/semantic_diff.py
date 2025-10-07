from sentence_transformers import SentenceTransformer, util

class SemanticDiffer:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)

    def compare_semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Compares two texts for semantic similarity using sentence embeddings.
        Returns a cosine similarity score between 0 and 1.
        """
        if not text1 or not text2:
            return 0.0

        embedding1 = self.model.encode(text1, convert_to_tensor=True)
        embedding2 = self.model.encode(text2, convert_to_tensor=True)

        # Ensure embeddings are not empty before calculating cosine similarity
        if embedding1.numel() == 0 or embedding2.numel() == 0:
            return 0.0

        cosine_similarity = util.cos_sim(embedding1, embedding2)
        return cosine_similarity.item()