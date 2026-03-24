"""
rag_engine.py
Core RAG pipeline: load documents → chunk → embed → store in ChromaDB → retrieve + generate.
"""

import os
import hashlib
import logging
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from openai import OpenAI

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# Configuration (read from environment)
# ──────────────────────────────────────────────
KNOWLEDGE_DIR   = os.getenv("KNOWLEDGE_DIR", "knowledge_base")
CHROMA_PATH     = os.getenv("CHROMA_PATH",   "data/chroma_db")
EMBED_MODEL     = os.getenv("EMBED_MODEL",   "all-MiniLM-L6-v2")
GROQ_API_KEY    = os.getenv("GROQ_API_KEY", "")
LLM_MODEL       = os.getenv("LLM_MODEL",    "llama-3.3-70b-versatile")
TOP_K           = int(os.getenv("TOP_K", "3"))
CHUNK_SIZE      = int(os.getenv("CHUNK_SIZE", "400"))
CHUNK_OVERLAP   = int(os.getenv("CHUNK_OVERLAP", "80"))
COLLECTION_NAME = "knowledge_base"


# ──────────────────────────────────────────────
# Text chunker
# ──────────────────────────────────────────────
def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks by character count."""
    chunks, start = [], 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end].strip())
        start += size - overlap
    return [c for c in chunks if len(c) > 30]   # drop tiny tail fragments


# ──────────────────────────────────────────────
# RAGEngine
# ──────────────────────────────────────────────
class RAGEngine:
    def __init__(self):
        logger.info("Initialising RAG engine…")

        # Embedding model (runs locally via sentence-transformers)
        self.embedder = SentenceTransformer(EMBED_MODEL)
        logger.info(f"Embedding model loaded: {EMBED_MODEL}")

        # ChromaDB (persistent, local)
        os.makedirs(CHROMA_PATH, exist_ok=True)
        self.chroma = chromadb.PersistentClient(
            path=CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.chroma.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

        # Groq uses OpenAI-compatible SDK, just different base_url
        self.llm = OpenAI(
                api_key=GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1",
            )

        # Ingest documents on startup
        self._ingest_knowledge_base()
        logger.info("RAG engine ready.")

    # ── Ingestion ──────────────────────────────
    def _doc_id(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()[:12]

    def _ingest_knowledge_base(self):
        """Load every .md / .txt file from KNOWLEDGE_DIR into ChromaDB."""
        kb_path = Path(KNOWLEDGE_DIR)
        if not kb_path.exists():
            logger.warning(f"Knowledge dir '{KNOWLEDGE_DIR}' not found — skipping ingest.")
            return

        files = list(kb_path.glob("*.md")) + list(kb_path.glob("*.txt"))
        if not files:
            logger.warning("No documents found in knowledge base directory.")
            return

        new_docs = 0
        for fpath in files:
            source = fpath.name
            raw = fpath.read_text(encoding="utf-8")
            chunks = chunk_text(raw)

            for i, chunk in enumerate(chunks):
                doc_id = f"{source}::{i}::{self._doc_id(chunk)}"

                # Skip if already stored
                existing = self.collection.get(ids=[doc_id])
                if existing["ids"]:
                    continue

                embedding = self.embedder.encode(chunk).tolist()
                self.collection.add(
                    ids=[doc_id],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{"source": source, "chunk_index": i}],
                )
                new_docs += 1

        total = self.collection.count()
        logger.info(f"Ingest complete — {new_docs} new chunks added ({total} total).")

    def reload_knowledge_base(self):
        """Public method to re-ingest (call after adding new documents)."""
        self._ingest_knowledge_base()

    # ── Retrieval ──────────────────────────────
    def retrieve(self, query: str, top_k: int = TOP_K) -> list[dict]:
        """Return top-k chunks most similar to the query."""
        query_emb = self.embedder.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[query_emb],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        chunks = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunks.append({
                "text":     doc,
                "source":   meta.get("source", "unknown"),
                "score":    round(1 - dist, 4),   # cosine similarity
            })
        return chunks

    # ── Generation ─────────────────────────────
    def answer(self, query: str) -> dict:
        """
        Full RAG pipeline:
          1. Retrieve relevant chunks.
          2. Build prompt.
          3. Call LLM.
          4. Return answer + sources.
        """
        chunks = self.retrieve(query)
        if not chunks:
            return {
                "answer":  "I couldn't find relevant information in the knowledge base.",
                "sources": [],
            }

        # Build context block
        context_parts = []
        for i, c in enumerate(chunks, 1):
            context_parts.append(f"[Source {i}: {c['source']}]\n{c['text']}")
        context = "\n\n---\n\n".join(context_parts)

        system_prompt = (
            "You are a helpful assistant. Answer the user's question using ONLY the "
            "context provided below. If the answer is not in the context, say so honestly. "
            "Be concise and clear. Cite which source(s) helped you if relevant."
        )
        user_prompt = f"Context:\n{context}\n\nQuestion: {query}"

        response = self.llm.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=600,
        )

        answer_text = response.choices[0].message.content.strip()
        sources = list({c["source"] for c in chunks})   # deduplicated

        return {
            "answer":  answer_text,
            "sources": sources,
            "chunks":  chunks,          # full chunks for /summarize
        }

    # ── Summarise last chunks ───────────────────
    def summarize_chunks(self, chunks: list[dict]) -> str:
        """Summarise the retrieved chunks from the last query."""
        if not chunks:
            return "Nothing to summarise."
        combined = "\n\n".join(c["text"] for c in chunks)
        response = self.llm.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": "Summarise the following text concisely in 3–5 bullet points."},
                {"role": "user",   "content": combined},
            ],
            temperature=0.3,
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
