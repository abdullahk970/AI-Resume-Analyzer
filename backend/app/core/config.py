from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="AI Resume Analyzer")
    api_prefix: str = Field(default="/api/v1")
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    debug: bool = Field(default=False)

    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_embed_model: str = Field(default="all-minilm:latest")
    ollama_llm_model: str = Field(default="phi:latest")

    chroma_persist_dir: str = Field(default=str(ROOT_DIR / "data" / "vector_db"))
    chroma_collection: str = Field(default="resumes")
    upload_dir: str = Field(default=str(ROOT_DIR / "data" / "uploads"))

    max_chunks: int = Field(default=32)
    chunk_size: int = Field(default=700)
    chunk_overlap: int = Field(default=120)
    top_k: int = Field(default=5)

    @field_validator("chroma_persist_dir", "upload_dir")
    @classmethod
    def validate_local_paths(cls, value: str) -> str:
        path = Path(value)
        if not path.is_absolute():
            path = ROOT_DIR / path
        return str(path.resolve())


@lru_cache
def get_settings() -> Settings:
    return Settings()
