
from sentence_transformers import SentenceTransformer
from functools import lru_cache


@lru_cache(maxsize=2)
def load_model(model_name):
    return SentenceTransformer(model_name)


class EmbeddingModel:

    def __init__(self, model_name="all-MiniLM-L6-v2"):

        print("Loading embedding model...")

        self.model = load_model(model_name)

        print("Embedding model loaded successfully!")

    def generate_embeddings(self, texts):
        """
        Convert text chunks into numerical vectors.
        """

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings

    def generate_single_embedding(self, text):
        """
        Generate embedding for a user question.
        """

        embedding = self.model.encode(
            [text],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding
