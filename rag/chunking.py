
import re
import fitz


# --------------------------------------------------
# 1. EXTRACT TEXT FROM PDF
# --------------------------------------------------

def extract_text_from_pdf(pdf_path):
    """
    Extract text from a PDF file.
    Preserve page numbers for source references.
    """

    extracted_pages = []

    with fitz.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text("text").strip()

            if page_text:

                extracted_pages.append(
                    f"\n--- Page {page_number} ---\n"
                    f"{page_text}"
                )

    return "\n".join(extracted_pages)


# --------------------------------------------------
# 2. SPLIT TEXT INTO PAGES
# --------------------------------------------------

def split_into_pages(text):
    """
    Split extracted PDF text into individual pages.
    """

    pages = re.split(
        r"--- Page (\d+) ---",
        text
    )

    page_data = []

    for i in range(1, len(pages), 2):

        page_number = int(pages[i])
        page_text = pages[i + 1].strip()

        if page_text:

            page_data.append({
                "page": page_number,
                "text": page_text
            })

    return page_data


# --------------------------------------------------
# 3. CREATE TEXT CHUNKS
# --------------------------------------------------

def create_chunks(text, chunk_size=1000, overlap=200):
    """
    Split PDF text into overlapping chunks.
    Preserve page numbers.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    pages = split_into_pages(text)

    chunks = []

    chunk_id = 0

    for page in pages:

        page_text = page["text"]

        start = 0

        while start < len(page_text):

            end = start + chunk_size

            chunk_text = page_text[start:end].strip()

            if chunk_text:

                chunks.append({
                    "chunk_id": chunk_id,
                    "page": page["page"],
                    "text": chunk_text
                })

                chunk_id += 1

            if end >= len(page_text):
                break

            start = end - overlap

    return chunks
