# RAG Chatbot – AI Document Question Answering System

An AI-powered document chatbot built using **Python, Streamlit, SQLite, FAISS, Sentence Transformers and Ollama**.

The application allows users to upload PDF documents and ask questions about their contents. It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers using a locally running Large Language Model (LLM).

**GitHub Repository:** [4dv4ith/RAG_chatbot](https://github.com/4dv4ith/RAG_chatbot)

---

## 1. Introduction

Searching through lengthy PDF documents manually can be time-consuming. This project provides an intelligent chatbot that allows users to interact with their documents through natural language questions.

The system follows a Retrieval-Augmented Generation (RAG) architecture. Instead of relying only on the general knowledge of a language model, the application retrieves relevant content from uploaded documents and provides it as context to generate answers.

The application supports two main roles:

- **Admin:** Registers, manages documents and uploads PDF files.
- **User:** Registers, logs in and asks questions about available documents.

The RAG system processes uploaded documents, converts their content into numerical embeddings, stores the embeddings in a FAISS vector index and retrieves relevant information whenever a user asks a question.

## 2. Key Features

- User registration and authentication.
- Admin registration and authentication.
- Role-based access.
- Admin dashboard.
- PDF document upload and management.
- PDF text extraction.
- Text chunking and preprocessing.
- Semantic embeddings using Sentence Transformers.
- Vector storage and similarity search using FAISS.
- Context-based answer generation using Ollama.
- Chat history management.
- Source-based responses.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| SQLite | Database management |
| PyMuPDF | PDF text extraction |
| Sentence Transformers | Text embeddings |
| FAISS | Vector storage and similarity search |
| Ollama | Local LLM inference |
| Qwen3:4b | Language model |
| NumPy | Numerical operations |

## 4. System Architecture

The application follows two main workflows.

### 4.1 Document Ingestion Workflow

When an administrator uploads a PDF document, the system processes it through the following steps:

1. PDF upload.
2. Text extraction.
3. Text cleaning and preprocessing.
4. Text chunking.
5. Embedding generation.
6. FAISS vector indexing.
7. Metadata storage.

### 4.2 Question Answering Workflow

When a user asks a question:

1. The user submits a question.
2. The question is converted into an embedding.
3. FAISS searches for relevant document chunks.
4. The retrieved content is passed as context.
5. Ollama generates an answer using the retrieved information.
6. The answer and relevant sources are displayed to the user.

## 5. Project Structure

```text
RAG_chatbot/
│
├── app.py
├── database.py
├── init_db.py
├── auth.py
├── requirements.txt
│
├── pages/
│   ├── 1_User_Registration.py
│   ├── 2_Admin_Registration.py
│   ├── 3_Login.py
│   ├── 4_Admin_Dashboard.py
│   ├── 5_User_Chat.py
│   └── 6_Admin_Documents.py
│
├── rag/
│   ├── __init__.py
│   ├── chunking.py
│   ├── document_manager.py
│   ├── embeddings.py
│   ├── ingestion.py
│   ├── llm.py
│   ├── pipeline.py
│   ├── retriever.py
│   └── vector_store.py
│
├── uploads/
├── data/
│
└── README.md
```

**Note:** The `uploads/` and `data/` folders, database, FAISS index and metadata files are generated or populated during application use. They may not exist in a fresh clone.

## 6. Installation and Setup

Follow these steps to run the project on your local computer.

### Step 1: Clone the GitHub repository

Open your terminal and execute:

```bash
git clone https://github.com/4dv4ith/RAG_chatbot.git
```

Navigate into the project directory:

```bash
cd RAG_chatbot
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Ollama

Download and install Ollama:

https://ollama.com/

After installation, download the required language model:

```bash
ollama pull qwen3:4b
```

Make sure the Ollama application is running before using the chatbot.

### Step 5: Initialize the database

**Important: Database initialization is required before starting the application.**

This repository contains the application source code only. The previously generated SQLite database has been removed.

Execute the following command:

```bash
python init_db.py
```

This initializes the SQLite database and creates the required database tables according to the project's schema.

Do not skip this step when setting up the project for the first time.

### Step 6: Run the Streamlit application

After completing database initialization, execute:

```bash
streamlit run app.py
```

Open the local application in your browser:

```text
http://localhost:8501
```

## 7. First-Time Application Workflow

After successfully launching the application, follow these steps.

### Admin Workflow

1. Open the admin registration page.
2. Create an admin account using the required registration key.
3. Log in using the admin credentials.
4. Open the admin dashboard.
5. Navigate to document management.
6. Upload a PDF document.
7. Allow the system to process the document.
8. Verify that the document has been successfully indexed.

### User Workflow

1. Open the user registration page.
2. Create a user account.
3. Navigate to the login page.
4. Log in using the registered credentials.
5. Open the chatbot interface.
6. Enter a question related to the uploaded PDF.
7. View the generated answer and its supporting sources.

## 8. Important: Fresh Project Setup

The repository intentionally excludes previously generated runtime files. Only the application code and project configuration are maintained in GitHub.

The following data must be recreated when setting up the project:

| Component | Required action |
|---|---|
| SQLite database | Run `python init_db.py` |
| Uploaded PDF documents | Upload documents again |
| Extracted document text | Generated during ingestion |
| Text chunks | Generated during ingestion |
| Embeddings | Generated during ingestion |
| FAISS vector index | Generated during ingestion |
| Metadata files | Generated during ingestion |

**Important:** The chatbot cannot answer questions about documents until at least one PDF has been uploaded and successfully processed.

## 9. Simplified Code Architecture

This version keeps the existing Streamlit, SQLite, PDF, FAISS and Ollama workflow without introducing FastAPI or changing the database schema, page routes, upload folders, FAISS filenames or metadata format.

The code is organized to make the implementation easier to understand and maintain.

- `auth.py` contains shared registration, login, role-check and logout functions.
- Registration pages use a common registration function.
- Login retrieves an account using its email instead of reading every account.
- `database.py` contains database operations and reusable query helpers.
- `rag/pipeline.py` combines retrieval, source formatting and answer generation into one workflow.
- The embedding model, FAISS retriever and Ollama client are reused rather than recreated for every question.
- The chat page delegates RAG processing to `answer_question()`.

## 10. Teaching Sequence

The project can be implemented and studied in the following order:

1. Streamlit pages and navigation.
2. SQLite database and database operations.
3. User and admin registration.
4. Login and role-based authentication.
5. PDF upload and text extraction.
6. Text chunking and preprocessing.
7. Embedding generation.
8. FAISS vector storage.
9. Similarity search and retrieval.
10. RAG pipeline and Ollama answer generation.
11. Chat history and source display.
12. Testing and application deployment.

## 11. Troubleshooting

### Database not found or tables missing

Run:

```bash
python init_db.py
```

Then restart the application.

### Ollama connection error

Make sure Ollama is installed and running.

Check the downloaded model:

```bash
ollama list
```

If the model is missing:

```bash
ollama pull qwen3:4b
```

### Missing Python packages

Activate your virtual environment and run:

```bash
pip install -r requirements.txt
```

### No document-related answers

Check the following:

- A PDF document has been uploaded.
- Document ingestion completed successfully.
- Embeddings and FAISS index were generated.
- The Ollama application is running.
- The configured model is available.

### FAISS index or metadata missing

Upload and process the PDF documents again through the admin document management interface.

## 12. Security and Deployment Notes

- Never upload passwords, database credentials or secret keys to GitHub.
- Do not commit private PDF documents or user data.
- Keep local database files and generated vector indexes out of the public repository.
- The existing admin registration key is retained for the current registration workflow. Do not expose it in a public repository.
- For production deployment, move the admin registration key into Streamlit secrets or an environment variable and rotate the existing key.
- Use appropriate authentication and access controls before making the application publicly available.

## 13. Future Enhancements

Possible future improvements include:

- Support for multiple document formats.
- Improved retrieval and reranking.
- Document-level access control.
- Better source references.
- Conversation memory.
- Cloud-based deployment.
- Multi-organization support.
- Performance optimization.

## 14. Author

**Developed as an AI-powered document question-answering application using Retrieval-Augmented Generation (RAG).**

---

**GitHub Repository:** https://github.com/4dv4ith/RAG_chatbot

If you find this project useful, consider giving the repository a star on GitHub.
