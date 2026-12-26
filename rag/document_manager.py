
from pathlib import Path

from rag.vector_store import VectorStore


class DocumentManager:

    def __init__(self, base_dir="."):

        self.base_dir = Path(base_dir)

        self.index_path = (
            self.base_dir / "vector_db" / "index.faiss"
        )

        self.metadata_path = (
            self.base_dir / "vector_db" / "metadata.json"
        )

    # ======================================
    # DELETE DOCUMENT VECTORS
    # ======================================

    def delete_document_vectors(self, document_id):

        # Check whether FAISS index exists
        if not self.index_path.exists():
            return 0

        if not self.metadata_path.exists():
            raise FileNotFoundError(
                "FAISS metadata file is missing"
            )

        # Load existing vector store
        vector_store = VectorStore()

        vector_store.load_index(
            self.index_path,
            self.metadata_path
        )

        # Remove vectors belonging to document
        deleted_count = vector_store.delete_document(
            document_id
        )

        # Save updated index and metadata
        if deleted_count > 0:

            vector_store.save_index(
                self.index_path,
                self.metadata_path
            )

        print("Document ID:", document_id)
        print("Deleted vectors:", deleted_count)

        return deleted_count
