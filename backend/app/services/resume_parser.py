from dataclasses import dataclass
from pathlib import Path
import logging

import pdfplumber
from pypdf import PdfReader

from app.utils.text import (
    chunk_text,
    extract_candidate_name,
    extract_email,
    extract_phone,
    extract_skills,
    normalize_text,
)

logger = logging.getLogger(__name__)


@dataclass
class ParsedResume:
    raw_text: str
    cleaned_text: str
    chunks: list[str]
    name: str | None
    email: str | None
    phone: str | None
    skills: list[str]


class ResumeParserService:
    """Extract and normalize resume content from PDF files."""

    def __init__(self, chunk_size: int, chunk_overlap: int, max_chunks: int) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.max_chunks = max_chunks

    def parse_pdf(self, pdf_path: Path) -> ParsedResume:
        text = self._extract_with_pdfplumber(pdf_path)
        if not text.strip():
            logger.info("pdfplumber extraction was empty; using pypdf fallback")
            text = self._extract_with_pypdf(pdf_path)

        cleaned = normalize_text(text)
        if not cleaned:
            raise ValueError("Unable to extract readable text from the PDF resume.")

        chunks = chunk_text(cleaned, chunk_size=self.chunk_size, overlap=self.chunk_overlap)
        chunks = chunks[: self.max_chunks]

        return ParsedResume(
            raw_text=text,
            cleaned_text=cleaned,
            chunks=chunks,
            name=extract_candidate_name(cleaned),
            email=extract_email(cleaned),
            phone=extract_phone(cleaned),
            skills=extract_skills(cleaned),
        )

    @staticmethod
    def _extract_with_pdfplumber(pdf_path: Path) -> str:
        pages: list[str] = []
        try:
            with pdfplumber.open(str(pdf_path)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    if text.strip():
                        pages.append(text)
        except Exception as exc:
            logger.warning("pdfplumber extraction failed: %s", exc)
        return "\n\n".join(pages)

    @staticmethod
    def _extract_with_pypdf(pdf_path: Path) -> str:
        pages: list[str] = []
        try:
            reader = PdfReader(str(pdf_path))
            for page in reader.pages:
                text = page.extract_text() or ""
                if text.strip():
                    pages.append(text)
        except Exception as exc:
            logger.warning("pypdf extraction failed: %s", exc)
        return "\n\n".join(pages)
