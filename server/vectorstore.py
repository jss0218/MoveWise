import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List

try:
    from pinecone import Pinecone
except ImportError:
    Pinecone = None


@dataclass
class StoredDocument:
    neighborhood: str
    text: str
    source: str
    url: str


class MoveWiseVectorStore:
    def __init__(self) -> None:
        self._docs: List[StoredDocument] = []
        self._pinecone_index = None

        api_key = os.getenv("PINECONE_API_KEY", "")
        index_name = os.getenv("PINECONE_INDEX", "movewise")

        if Pinecone and api_key:
            try:
                pc = Pinecone(api_key=api_key)
                self._pinecone_index = pc.Index(index_name)
            except Exception:
                self._pinecone_index = None

    def _tokenize(self, text: str) -> set:
        return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))

    def upsert_documents(self, neighborhood: str, documents: List[Dict[str, str]]) -> None:
        for doc in documents:
            self._docs.append(
                StoredDocument(
                    neighborhood=neighborhood,
                    text=doc.get("text", ""),
                    source=doc.get("source", "unknown"),
                    url=doc.get("url", ""),
                )
            )

        # Pinecone integration can be added here with real embeddings for production.

    def query(self, neighborhood: str, query_text: str, top_k: int = 4) -> List[Dict[str, Any]]:
        query_tokens = self._tokenize(query_text)
        scored = []

        for doc in self._docs:
            if doc.neighborhood != neighborhood:
                continue
            overlap = len(query_tokens & self._tokenize(doc.text))
            if overlap == 0 and query_tokens:
                continue
            scored.append((overlap, doc))

        scored.sort(key=lambda item: item[0], reverse=True)

        return [
            {
                "text": item.text,
                "source": item.source,
                "url": item.url,
            }
            for _, item in scored[:top_k]
        ]
