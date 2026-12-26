
from rag.document_manager import DocumentManager

manager = DocumentManager()

deleted_count = manager.delete_document_vectors(999)

print("\nDELETION RESULT")
print("Deleted vectors:", deleted_count)
