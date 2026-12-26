from pathlib import Path
import streamlit as st
from rag.retriever import Retriever
from rag.llm import LLM


@st.cache_resource
def get_retriever(index_path, metadata_path, index_stamp, metadata_stamp):
    """Reuse FAISS and embedding model until either saved file changes."""
    return Retriever(index_path, metadata_path)


@st.cache_resource
def get_llm(model_name="qwen3:4b"):
    return LLM(model_name)


def answer_question(question, base_dir, top_k=3):
    """Retrieve document passages and generate an answer with Ollama."""
    folder = Path(base_dir) / "vector_db"
    index, metadata = folder / "index.faiss", folder / "metadata.json"
    if not index.exists() or not metadata.exists():
        return "No indexed documents are available. Ask the administrator to upload a PDF.", []

    retriever = get_retriever(
        str(index), str(metadata), index.stat().st_mtime_ns,
        metadata.stat().st_mtime_ns
    )
    chunks = retriever.retrieve(question, top_k)
    if not chunks:
        return "I could not find relevant information in the uploaded documents.", []

    sources, context = [], []
    for item in chunks:
        filename, page = item.get("filename") or "Unknown document", item.get("page", "Unknown")
        context.append(f"Source: {filename}\nPage: {page}\n\n{item['text']}")
        source = {"filename": filename, "page": page}
        if source not in sources:
            sources.append(source)

    answer = get_llm().generate_answer(question, "\n\n".join(context))
    return answer, sources
