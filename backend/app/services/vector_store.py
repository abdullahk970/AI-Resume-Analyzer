from pathlib import Path
from typing import Any
import logging

from langchain_community.vectorstores import Chroma

from app.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class VectorStoreService:
    """Store and retrieve resume chunks in a local Chroma DB."""

    def __init__(self, persist_dir: str, collection_name: str, embedding_service: EmbeddingService) -> None:
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self._store = Chroma(
            collection_name=collection_name,
            embedding_function=embedding_service.embeddings,
            persist_directory=persist_dir,
        )

    def index_resume_chunks(self, analysis_id: str, chunks: list[str]) -> list[str]:
        if not chunks:
            return []

        ids = [f"{analysis_id}-{idx}" for idx, _ in enumerate(chunks)]
        metadatas = [{"analysis_id": analysis_id, "chunk_index": idx} for idx, _ in enumerate(chunks)]

        try:
            self._store.add_texts(texts=chunks, metadatas=metadatas, ids=ids)
            return ids
        except Exception as exc:
            logger.warning("Vector indexing skipped due to embedding/vector error: %s", exc)
            return []

    def query_resume_chunks(self, analysis_id: str, query: str, top_k: int) -> list[dict[str, Any]]:
        if not query.strip():
            return []

        try:
            docs = self._store.similarity_search_with_score(
                query=query,
                k=top_k,
                filter={"analysis_id": analysis_id},
            )
        except Exception as exc:
            logger.warning("Vector retrieval skipped due to embedding/vector error: %s", exc)
            return []

        results: list[dict[str, Any]] = []
        for doc, distance in docs:
            # Chroma returns distance-like values where lower means closer.
            normalized_score = (1.0 / (1.0 + float(distance))) * 100.0
            normalized_score = max(0.0, min(100.0, normalized_score))
            results.append(
                {
                    "text": doc.page_content,
                    "score": round(normalized_score, 2),
                    "metadata": doc.metadata,
                }
            )

        return results
