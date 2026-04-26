from functools import lru_cache

from app.core.config import get_settings
from app.services.analyzer_service import AnalyzerService
from app.services.embedding_service import EmbeddingService
from app.services.feedback_service import FeedbackService
from app.services.matching_service import MatchingService
from app.services.resume_parser import ResumeParserService
from app.services.vector_store import VectorStoreService


@lru_cache
def get_resume_parser_service() -> ResumeParserService:
    settings = get_settings()
    return ResumeParserService(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        max_chunks=settings.max_chunks,
    )


@lru_cache
def get_embedding_service() -> EmbeddingService:
    settings = get_settings()
    return EmbeddingService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_embed_model,
    )


@lru_cache
def get_matching_service() -> MatchingService:
    return MatchingService(embedding_service=get_embedding_service())


@lru_cache
def get_vector_store_service() -> VectorStoreService:
    settings = get_settings()
    return VectorStoreService(
        persist_dir=settings.chroma_persist_dir,
        collection_name=settings.chroma_collection,
        embedding_service=get_embedding_service(),
    )


@lru_cache
def get_feedback_service() -> FeedbackService:
    settings = get_settings()
    return FeedbackService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_llm_model,
    )


@lru_cache
def get_analyzer_service() -> AnalyzerService:
    return AnalyzerService(
        settings=get_settings(),
        resume_parser=get_resume_parser_service(),
        matching_service=get_matching_service(),
        vector_store=get_vector_store_service(),
        feedback_service=get_feedback_service(),
    )
