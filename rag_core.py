from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from document_loader import extract_text

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
SYSTEM_PROMPT = (
    "You are the Hong Kong Student Policy AI Assistant. Answer only from the supplied "
    "source passages. If the passages do not contain the answer, say: 'I could not find "
    "that in the uploaded documents.' Do not invent policies, deadlines, or requirements. "
    "Cite source labels such as [1] or [2] when relevant."
)


@dataclass(frozen=True)
class Chunk:
    text: str
    source: str


@dataclass
class KnowledgeBase:
    chunks: list[Chunk]
    index: Any
    embedder: Any


def _fallback_split(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Simple deterministic splitter used when optional RAG packages are not installed."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def chunk_document(text: str, source: str, chunk_size: int = 800, overlap: int = 120) -> list[Chunk]:
    if not text.strip():
        return []
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        parts = splitter.split_text(text)
    except ImportError:
        parts = _fallback_split(text, chunk_size, overlap)
    return [Chunk(text=part, source=source) for part in parts if part.strip()]


def build_knowledge_base(paths: list[Path]) -> KnowledgeBase:
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer

    chunks: list[Chunk] = []
    for path in paths:
        chunks.extend(chunk_document(extract_text(path), path.name))
    if not chunks:
        raise ValueError("No readable text was found in the uploaded documents.")

    embedder = SentenceTransformer(EMBEDDING_MODEL)
    vectors = embedder.encode([chunk.text for chunk in chunks], convert_to_numpy=True, normalize_embeddings=True)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(np.asarray(vectors, dtype=np.float32))
    return KnowledgeBase(chunks=chunks, index=index, embedder=embedder)


def retrieve(knowledge_base: KnowledgeBase, question: str, limit: int = 4) -> list[tuple[Chunk, float]]:
    import numpy as np

    if not question.strip():
        return []
    query = knowledge_base.embedder.encode([question], convert_to_numpy=True, normalize_embeddings=True)
    scores, ids = knowledge_base.index.search(np.asarray(query, dtype=np.float32), limit)
    return [
        (knowledge_base.chunks[chunk_id], float(score))
        for score, chunk_id in zip(scores[0], ids[0])
        if chunk_id >= 0
    ]


def answer(question: str, matches: list[tuple[Chunk, float]]) -> str:
    from groq import Groq

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Set GROQ_API_KEY in .env before asking a question.")
    if not matches:
        return "I could not find that in the uploaded documents."

    context = "\n\n".join(
        f"[{number}] Source: {chunk.source}\n{chunk.text}"
        for number, (chunk, _) in enumerate(matches, start=1)
    )
    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b"),
        temperature=0.1,
        max_completion_tokens=500,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Source passages:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return completion.choices[0].message.content or "I could not generate an answer."
