# AI Document Chatbot — simplified refactor

This version keeps the existing Streamlit + SQLite + PDF + FAISS + Ollama workflow.
It does not introduce FastAPI or change the database schema, page routes, upload folders,
FAISS file names, or metadata format.

## Run

```bash
python -m venv venv
# Windows
venv\\Scripts\\activate
pip install -r requirements.txt
ollama pull qwen3:4b
streamlit run app.py
```

Make sure the Ollama application is running before asking questions.

## Simplifications in this pass

- `auth.py` contains shared registration, login, role-check and logout functions.
- Registration pages now call one shared registration function.
- Login looks up a single account by email instead of reading every account.
- `Database` has small query helpers for user lookup, counts and a user's chat history.
- `rag/pipeline.py` combines retrieval, source formatting and answer generation into one teachable workflow.
- The embedding model, FAISS retriever and Ollama client are reused rather than recreated for every question.
- The chat page delegates the RAG work to `answer_question()` and keeps the same chat history and source display.

## Existing data compatibility

The existing SQLite database, uploaded documents, extracted text, FAISS index and JSON metadata
are retained in this copy of the project. Keep a backup before making changes or re-ingesting documents.

## Teaching sequence

1. Streamlit pages and navigation.
2. SQLite and `database.py`.
3. Registration and login through `auth.py`.
4. PDF upload and extraction in the admin documents page.
5. Chunking and embeddings in `rag/`.
6. FAISS storage and retrieval.
7. `rag/pipeline.py` and Ollama answer generation.

## Important deployment note

The original admin registration key is retained to avoid changing the existing registration workflow.
For a real deployment, move it out of source code into Streamlit secrets or an environment variable,
and rotate the key. Do not expose the key in a public repository.
