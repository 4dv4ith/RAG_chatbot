
import streamlit as st
import fitz
import uuid

from pathlib import Path

from database import Database
from rag.ingestion import DocumentIngestion
from rag.document_manager import DocumentManager
from auth import require_role, logout


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Admin - Document Management",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

db = Database()


# --------------------------------------------------
# AUTHENTICATION
# --------------------------------------------------

require_role("admin")


# --------------------------------------------------
# DIRECTORIES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FOLDER = BASE_DIR / "uploads" / "documents"

TEXT_FOLDER = BASE_DIR / "uploads" / "extracted_text"

PDF_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)

TEXT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Document Management")

st.write(
    "Upload, process, view and delete PDF documents."
)

st.divider()


# ==================================================
# 1. UPLOAD AND PROCESS DOCUMENT
# ==================================================

st.subheader("1. Upload New Document")

uploaded_file = st.file_uploader(
    "Select PDF Document",
    type=["pdf"]
)


if uploaded_file is not None:

    st.write("Selected file:", uploaded_file.name)

    if st.button("Upload and Process PDF"):

        pdf_path = None
        text_path = None
        document_id = None

        try:

            # ------------------------------------------
            # STEP 1: READ PDF
            # ------------------------------------------

            pdf_bytes = uploaded_file.getvalue()

            if not pdf_bytes:

                raise ValueError(
                    "Uploaded file is empty."
                )


            # ------------------------------------------
            # STEP 2: GENERATE UNIQUE FILE ID
            # ------------------------------------------

            file_id = uuid.uuid4().hex

            pdf_path = PDF_FOLDER / f"{file_id}.pdf"

            text_path = TEXT_FOLDER / f"{file_id}.txt"


            # ------------------------------------------
            # STEP 3: EXTRACT PDF TEXT
            # ------------------------------------------

            with st.spinner("Extracting PDF text..."):

                with fitz.open(
                    stream=pdf_bytes,
                    filetype="pdf"
                ) as pdf:

                    extracted_pages = []

                    for page_number, page in enumerate(
                        pdf,
                        start=1
                    ):

                        page_text = page.get_text(
                            "text"
                        ).strip()

                        if page_text:

                            extracted_pages.append(
                                f"\n--- Page {page_number} ---\n"
                                f"{page_text}"
                            )

                    extracted_text = "\n".join(
                        extracted_pages
                    )

                    page_count = len(pdf)


            if not extracted_text.strip():

                raise ValueError(
                    "No selectable text found. "
                    "OCR may be required for this PDF."
                )


            # ------------------------------------------
            # STEP 4: SAVE ORIGINAL PDF
            # ------------------------------------------

            pdf_path.write_bytes(pdf_bytes)


            # ------------------------------------------
            # STEP 5: SAVE EXTRACTED TEXT
            # ------------------------------------------

            text_path.write_text(
                extracted_text,
                encoding="utf-8"
            )


            # ------------------------------------------
            # STEP 6: CREATE DATABASE RECORD
            # ------------------------------------------

            document_id = db.create(
                "documents",
                {
                    "user_id": None,
                    "filename": uploaded_file.name,
                    "file_path": str(
                        pdf_path.relative_to(BASE_DIR)
                    ),
                    "status": "uploaded"
                }
            )


            # ------------------------------------------
            # STEP 7: AUTOMATIC RAG PROCESSING
            # ------------------------------------------

            with st.spinner(
                "Generating chunks, embeddings and FAISS index..."
            ):

                ingestion = DocumentIngestion(
                    BASE_DIR
                )

                result = ingestion.process_document(
                    extracted_text=extracted_text,
                    document_id=document_id,
                    filename=uploaded_file.name
                )


            # ------------------------------------------
            # STEP 8: UPDATE DOCUMENT STATUS
            # ------------------------------------------

            db.update(
                "documents",
                document_id,
                {
                    "status": "processed"
                }
            )


            # ------------------------------------------
            # STEP 9: DISPLAY RESULT
            # ------------------------------------------

            st.success(
                "Document uploaded and indexed successfully!"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "PDF Pages",
                page_count
            )

            col2.metric(
                "Generated Chunks",
                result["total_chunks"]
            )

            col3.metric(
                "Total FAISS Vectors",
                result["total_vectors"]
            )

            st.write("Document ID:", document_id)

            st.write("Filename:", uploaded_file.name)

            st.write(
                "Extracted Characters:",
                len(extracted_text)
            )

            st.write(
                "Embedding Dimensions:",
                result["embedding_dimension"]
            )

            st.rerun()


        except Exception as e:

            # ------------------------------------------
            # PROCESSING FAILURE
            # ------------------------------------------

            if document_id is not None:

                try:

                    db.update(
                        "documents",
                        document_id,
                        {
                            "status": "failed"
                        }
                    )

                except Exception:
                    pass

                st.warning(
                    "The document record and uploaded files "
                    "have been preserved for troubleshooting."
                )

            else:

                # Remove files if database record
                # was not created.

                for path in (pdf_path, text_path):

                    if path is not None and path.exists():

                        path.unlink()

            st.error(
                f"Document processing failed: {e}"
            )


st.divider()


# ==================================================
# 2. DISPLAY UPLOADED DOCUMENTS
# ==================================================

st.subheader("2. Uploaded Documents")


try:

    documents = db.read("documents")

    st.metric(
        "Total Documents",
        len(documents)
    )


    if documents:

        for document in documents:

            document_id = document[0]

            filename = document[2]

            file_path = document[3]

            status = document[4]

            created_at = document[5]


            # ------------------------------------------
            # DOCUMENT EXPANDER
            # ------------------------------------------

            with st.expander(
                f"📄 {filename} | ID: {document_id}"
            ):

                st.write(
                    "Document ID:",
                    document_id
                )

                st.write(
                    "Filename:",
                    filename
                )

                st.write(
                    "Uploaded:",
                    created_at
                )

                st.write(
                    "File path:",
                    file_path
                )


                # --------------------------------------
                # PROCESSING STATUS
                # --------------------------------------

                st.markdown("### Processing Status")

                if status == "processed":

                    st.success("Processed successfully")

                elif status == "uploaded":

                    st.info("Uploaded - awaiting processing")

                elif status == "failed":

                    st.error("Processing failed")

                else:

                    st.warning(f"Status: {status}")


                # --------------------------------------
                # EXTRACTED TEXT PREVIEW
                # --------------------------------------

                st.markdown("### Extracted Text")

                text_path = (
                    TEXT_FOLDER /
                    f"{Path(file_path).stem}.txt"
                ).resolve()

                if TEXT_FOLDER.resolve() not in text_path.parents:

                    st.error("Invalid extracted text file path.")

                elif text_path.exists():

                    with st.expander("View Extracted Text"):

                        extracted_text = text_path.read_text(
                            encoding="utf-8"
                        )

                        st.text_area(
                            "Extracted Content",
                            extracted_text,
                            height=250,
                            key=f"preview_{document_id}"
                        )

                else:

                    st.warning(
                        "Extracted text file not found."
                    )


                st.divider()


                # --------------------------------------
                # DELETE DOCUMENT
                # --------------------------------------

                st.markdown("### Delete Document")

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this document.",
                    key=f"confirm_delete_{document_id}"
                )

                if st.button(
                    "Delete Document",
                    key=f"delete_{document_id}",
                    disabled=not confirm_delete
                ):

                    try:

                        # ----------------------------------
                        # STEP 1: VALIDATE FILE PATHS
                        # ----------------------------------

                        stored_pdf = (
                            BASE_DIR / file_path
                        ).resolve()

                        stored_text = (
                            TEXT_FOLDER /
                            f"{Path(file_path).stem}.txt"
                        ).resolve()


                        if PDF_FOLDER.resolve() not in stored_pdf.parents:

                            raise ValueError(
                                "Invalid PDF file path."
                            )


                        if TEXT_FOLDER.resolve() not in stored_text.parents:

                            raise ValueError(
                                "Invalid text file path."
                            )


                        # ----------------------------------
                        # STEP 2: DELETE FAISS VECTORS
                        # ----------------------------------

                        with st.spinner(
                            "Removing document vectors..."
                        ):

                            manager = DocumentManager(
                                BASE_DIR
                            )

                            deleted_vectors = (
                                manager.delete_document_vectors(
                                    document_id
                                )
                            )


                        # ----------------------------------
                        # STEP 3: DELETE DATABASE RECORD
                        # ----------------------------------

                        deleted = db.delete(
                            "documents",
                            document_id
                        )


                        if deleted:

                            # ------------------------------
                            # STEP 4: DELETE PHYSICAL FILES
                            # ------------------------------

                            if stored_pdf.exists():

                                stored_pdf.unlink()


                            if stored_text.exists():

                                stored_text.unlink()


                            st.success(
                                "Document deleted successfully!"
                            )

                            st.write(
                                "Deleted document ID:",
                                document_id
                            )

                            st.write(
                                "Deleted FAISS vectors:",
                                deleted_vectors
                            )

                            st.rerun()


                        else:

                            st.warning(
                                "Document not found in database."
                            )


                    except Exception as e:

                        st.error(
                            f"Delete failed: {e}"
                        )


    else:

        st.info(
            "No documents uploaded yet."
        )


except Exception as e:

    st.error(
        f"Unable to load documents: {e}"
    )


# ==================================================
# 3. LOGOUT
# ==================================================

st.divider()

if st.button("Logout"):

    logout()
