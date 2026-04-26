import logging

from langchain_ollama import OllamaEmbeddings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Thin wrapper around Ollama embedding generation."""

    def __init__(self, base_url: str, model: str) -> None:
        self.model = model
        self._embeddings = OllamaEmbeddings(model=model, base_url=base_url)

    @property
    def embeddings(self) -> OllamaEmbeddings:
        return self._embeddings

    def embed_text(self, text: str) -> list[float]:
        if not text.strip():
            return []
        return self._embeddings.embed_query(text)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        cleaned = [item for item in texts if item and item.strip()]
        if not cleaned:
            return []
        return self._embeddings.embed_documents(cleaned)
