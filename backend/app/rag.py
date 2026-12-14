"""RAG pipeline: chunk -> embed + store (Chroma) -> retrieve -> answer with sources."""
import io
import os
import uuid

import chromadb
from anthropic import Anthropic
from pypdf import PdfReader

from .chunking import chunk_text

MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")

_chroma = chromadb.PersistentClient(path="./chroma_data")
# Chroma embeds documents with its default local embedding model.
_collection = _chroma.get_or_create_collection("documents")
_llm = None


def llm() -> Anthropic:
    global _llm
    if _llm is None:
        _llm = Anthropic()  # reads ANTHROPIC_API_KEY
    return _llm


def extract_text(filename: str, data: bytes) -> str:
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return data.decode("utf-8", errors="ignore")


def add_document(filename: str, data: bytes) -> int:
    chunks = chunk_text(extract_text(filename, data))
    if not chunks:
        return 0
    doc_id = uuid.uuid4().hex[:8]
    _collection.add(
        ids=[f"{doc_id}-{i}" for i in range(len(chunks))],
        documents=chunks,
        metadatas=[{"source": filename, "chunk": i} for i in range(len(chunks))],
    )
    return len(chunks)


def list_documents() -> list[str]:
    got = _collection.get(include=["metadatas"])
    return sorted({m["source"] for m in got["metadatas"]})


def retrieve(question: str, k: int = 4) -> list[dict]:
    if _collection.count() == 0:
        return []
    res = _collection.query(query_texts=[question], n_results=k)
    return [
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"]}
        for doc, meta in zip(res["documents"][0], res["metadatas"][0])
    ]


SYSTEM = (
    "You answer questions using ONLY the numbered context passages provided. "
    "Cite passages inline like [1], [2]. If the context does not contain the answer, "
    "say you could not find it in the uploaded documents. Do not use outside knowledge."
)


def answer(question: str) -> dict:
    sources = retrieve(question)
    if not sources:
        return {"answer": "No documents uploaded yet.", "sources": []}
    context = "\n\n".join(f"[{i+1}] ({s['source']}) {s['text']}" for i, s in enumerate(sources))
    msg = llm().messages.create(
        model=MODEL,
        max_tokens=800,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    return {"answer": msg.content[0].text, "sources": sources}
