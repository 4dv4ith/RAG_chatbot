
from pathlib import Path

from rag.chunking import create_chunks
from rag.embeddings import EmbeddingModel
from rag.vector_store import VectorStore


class DocumentIngestion:

    def __init__(self, base_dir="."):

        self.base_dir = Path(base_dir)

        self.index_path = (
            self.base_dir / "vector_db" / "index.faiss"
        )

        self.metadata_path = (
            self.base_dir / "vector_db" / "metadata.json"
        )

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.embedding_model = EmbeddingModel()

    def process_document(
        self,
        extracted_text,
        document_id,
        filename
    ):

        # Validate input
        if not extracted_text or not extracted_text.strip():
            raise ValueError("No text available for processing")

        if document_id is None:
            raise ValueError("Document ID is required")

        if not filename:
            raise ValueError("Filename is required")

        # 1. Create chunks
        chunks = create_chunks(
            extracted_text,
            chunk_size=1000,
            overlap=200
        )

        if not chunks:
            raise ValueError("No chunks generated")

        print("Total chunks:", len(chunks))

        # 2. Add document metadata
        for chunk in chunks:

            chunk["document_id"] = document_id
            chunk["filename"] = filename

        # 3. Generate embeddings
        chunk_texts = [
            chunk["text"] for chunk in chunks
        ]

        embeddings = self.embedding_model.generate_embeddings(
            chunk_texts
        )

        if len(embeddings) != len(chunks):
            raise ValueError("Embedding and chunk count mismatch")

        # 4. Load existing vector store
        vector_store = VectorStore()

        if self.index_path.exists() and self.metadata_path.exists():

            vector_store.load_index(
                self.index_path,
                self.metadata_path
            )

        elif self.index_path.exists() or self.metadata_path.exists():

            raise FileNotFoundError(
                "FAISS index and metadata are incomplete."
            )

        # 5. Add embeddings
        vector_store.add_embeddings(
            embeddings,
            chunks
        )

        # 6. Save vector store
        vector_store.save_index(
            self.index_path,
            self.metadata_path
        )

        # 7. Return processing information
        return {
            "document_id": document_id,
            "filename": filename,
            "total_chunks": len(chunks),
            "total_vectors": vector_store.index.ntotal,
            "embedding_dimension": vector_store.dimension
        }
