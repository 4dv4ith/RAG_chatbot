
from pathlib import Path

from rag.chunking import create_chunks


# Select an extracted PDF text file
folder = Path("uploads/extracted_text")

files = list(folder.glob("*.txt"))

if not files:
    print("No extracted text files found.")
    raise SystemExit

# Read first available document
text = files[0].read_text(encoding="utf-8")

# Create chunks
chunks = create_chunks(
    text,
    chunk_size=1000,
    overlap=200
)

print("Total chunks:", len(chunks))

# Display first three chunks
for chunk in chunks[:3]:

    print("\n-------------------------")

    print("Chunk ID:", chunk["chunk_id"])

    print("Page:", chunk["page"])

    print("Text:")

    print(chunk["text"])
