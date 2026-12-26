
import faiss
import numpy as np
import json

from pathlib import Path


class VectorStore:

    def __init__(self):

        self.index = None
        self.dimension = None
        self.metadata = []

    # ======================================
    # ADD EMBEDDINGS
    # ======================================

    def add_embeddings(self, embeddings, chunks):

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        if embeddings.ndim != 2:
            raise ValueError("Embeddings must be a 2D array")

        if len(embeddings) != len(chunks):
            raise ValueError("Embeddings and chunks count mismatch")

        if len(embeddings) == 0:
            return

        detected_dimension = embeddings.shape[1]

        if self.index is None:

            self.dimension = detected_dimension

            self.index = faiss.IndexFlatIP(
                self.dimension
            )

        elif detected_dimension != self.dimension:

            raise ValueError("Embedding dimension mismatch")

        self.index.add(embeddings)

        self.metadata.extend(chunks)

        print(f"Added {len(chunks)} chunks to FAISS.")
        print(f"Embedding dimension: {self.dimension}")
        print(f"Total vectors: {self.index.ntotal}")

    # ======================================
    # SEARCH
    # ======================================

    def search(self, query_embedding, top_k=3):

        if self.index is None or self.index.ntotal == 0:
            return []

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        ).reshape(1, -1)

        if query_embedding.shape[1] != self.dimension:
            raise ValueError("Query embedding dimension mismatch")

        top_k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(
            query_embedding,
            top_k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            metadata = self.metadata[idx]

            results.append({
                "score": float(score),
                "chunk_id": metadata["chunk_id"],
                "document_id": metadata.get("document_id"),
                "filename": metadata.get("filename"),
                "page": metadata["page"],
                "text": metadata["text"]
            })

        return results

    # ======================================
    # SAVE FAISS INDEX
    # ======================================

    def save_index(self, index_path, metadata_path):

        if self.index is None:
            raise ValueError("No FAISS index available to save")

        if len(self.metadata) != self.index.ntotal:
            raise ValueError("Index and metadata count mismatch")

        index_path = Path(index_path)
        metadata_path = Path(metadata_path)

        index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        metadata_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(index_path)
        )

        with open(
            metadata_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.metadata,
                file,
                ensure_ascii=False,
                indent=4
            )

        print("FAISS index saved successfully!")

    # ======================================
    # LOAD FAISS INDEX
    # ======================================

    def load_index(self, index_path, metadata_path):

        index_path = Path(index_path)
        metadata_path = Path(metadata_path)

        if not index_path.exists():
            raise FileNotFoundError("FAISS index file not found")

        if not metadata_path.exists():
            raise FileNotFoundError("FAISS metadata file not found")

        self.index = faiss.read_index(
            str(index_path)
        )

        self.dimension = self.index.d

        with open(
            metadata_path,
            "r",
            encoding="utf-8"
        ) as file:

            self.metadata = json.load(file)

        if len(self.metadata) != self.index.ntotal:
            raise ValueError("Index and metadata count mismatch")

        print("FAISS index loaded successfully!")
        print("Embedding dimension:", self.dimension)
        print("Total vectors:", self.index.ntotal)

    # ======================================
    # DELETE DOCUMENT VECTORS
    # ======================================

    def delete_document(self, document_id):

        if self.index is None:
            raise ValueError("FAISS index is not loaded")

        if len(self.metadata) != self.index.ntotal:
            raise ValueError("Index and metadata count mismatch")

        remaining_metadata = [
            item for item in self.metadata
            if item.get("document_id") != document_id
        ]

        deleted_count = (
            len(self.metadata) - len(remaining_metadata)
        )

        if deleted_count == 0:
            print("No vectors found for this document.")
            return 0

        remaining_vectors = []

        for vector_id, item in enumerate(self.metadata):

            if item.get("document_id") != document_id:

                vector = self.index.reconstruct(vector_id)

                remaining_vectors.append(vector)

        new_index = faiss.IndexFlatIP(
            self.dimension
        )

        if remaining_vectors:

            vectors = np.asarray(
                remaining_vectors,
                dtype="float32"
            )

            new_index.add(vectors)

        self.index = new_index
        self.metadata = remaining_metadata

        print(f"Deleted {deleted_count} vectors.")
        print(f"Remaining vectors: {self.index.ntotal}")

        return deleted_count
