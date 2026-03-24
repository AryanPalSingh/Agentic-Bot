"""
history.py
Per-user conversation history (last N interactions) and query-level caching.
"""

from collections import defaultdict, deque
import hashlib
import time
import logging

logger = logging.getLogger(__name__)


class HistoryManager:
    """
    Keeps the last MAX_HISTORY query/answer pairs per user.
    Also provides a simple in-memory cache keyed on query text.
    """

    MAX_HISTORY   = 3
    CACHE_TTL_SEC = 600   # 10 minutes

    def __init__(self):
        # user_id → deque of {"query": ..., "answer": ..., "sources": ..., "chunks": ...}
        self._history: dict[int, deque] = defaultdict(
            lambda: deque(maxlen=self.MAX_HISTORY)
        )

        # query_hash → {"result": ..., "ts": float}
        self._cache: dict[str, dict] = {}

    # ── History ────────────────────────────────
    def add(self, user_id: int, query: str, result: dict):
        entry = {
            "query":   query,
            "answer":  result.get("answer", ""),
            "sources": result.get("sources", []),
            "chunks":  result.get("chunks", []),
            "ts":      time.time(),
        }
        self._history[user_id].append(entry)
        logger.debug(f"History updated for user {user_id} — {len(self._history[user_id])} entries.")

    def get_history(self, user_id: int) -> list[dict]:
        return list(self._history[user_id])

    def last_chunks(self, user_id: int) -> list[dict]:
        """Return chunks from the most recent query."""
        h = self._history[user_id]
        if not h:
            return []
        return h[-1].get("chunks", [])

    def format_history(self, user_id: int) -> str:
        """Format history as readable text for display."""
        h = self.get_history(user_id)
        if not h:
            return "No history yet."
        lines = []
        for i, entry in enumerate(h, 1):
            lines.append(f"*{i}. Q:* {entry['query']}")
            lines.append(f"   *A:* {entry['answer'][:200]}{'…' if len(entry['answer']) > 200 else ''}")
        return "\n".join(lines)

    # ── Cache ──────────────────────────────────
    def _cache_key(self, query: str) -> str:
        return hashlib.md5(query.strip().lower().encode()).hexdigest()

    def get_cached(self, query: str) -> dict | None:
        key = self._cache_key(query)
        entry = self._cache.get(key)
        if not entry:
            return None
        if time.time() - entry["ts"] > self.CACHE_TTL_SEC:
            del self._cache[key]
            return None
        logger.info(f"Cache HIT for query: '{query[:60]}'")
        return entry["result"]

    def set_cached(self, query: str, result: dict):
        key = self._cache_key(query)
        self._cache[key] = {"result": result, "ts": time.time()}
        logger.info(f"Cache SET for query: '{query[:60]}'")

    def cache_size(self) -> int:
        return len(self._cache)
