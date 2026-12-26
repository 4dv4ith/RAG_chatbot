
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


class Retriever:

    def __init__(
        self,
        index_path="vector_db/index.faiss",
        metadata_path="vector_db/metadata.json"
    ):

        # Load embedding model
        self.embedding_model = EmbeddingModel()

        # Create vector store
        self.vector_store = VectorStore()

        # Load saved FAISS index
        self.vector_store.load_index(
            index_path,
            metadata_path
        )

    # ======================================
    # RETRIEVE RELEVANT DOCUMENT CHUNKS
    # ======================================

    def retrieve(self, question, top_k=3):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        # Generate question embedding
        query_embedding = (
            self.embedding_model.generate_single_embedding(
                question
            )
        )

        # Search FAISS
        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        return results
