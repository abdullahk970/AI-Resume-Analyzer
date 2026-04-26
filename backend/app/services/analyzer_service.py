import asyncio
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import Settings
from app.schemas.analyze import AnalyzeResponse, CandidateInfo, SectionMatch
from app.services.feedback_service import FeedbackService
from app.services.matching_service import MatchingService
from app.services.resume_parser import ResumeParserService
from app.services.vector_store import VectorStoreService
from app.utils.text import extract_skills

logger = logging.getLogger(__name__)


class AnalyzerService:
    """Orchestrate end-to-end resume analysis."""

    def __init__(
        self,
        settings: Settings,
        resume_parser: ResumeParserService,
        matching_service: MatchingService,
        vector_store: VectorStoreService,
        feedback_service: FeedbackService,
    ) -> None:
        self.settings = settings
        self.resume_parser = resume_parser
        self.matching_service = matching_service
        self.vector_store = vector_store
        self.feedback_service = feedback_service

        Path(self.settings.upload_dir).mkdir(parents=True, exist_ok=True)
        Path(self.settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
        self.feedback_timeout_seconds = 75

    async def analyze_resume(
        self,
        resume_file: UploadFile,
        job_description: str,
        top_k: int | None = None,
    ) -> AnalyzeResponse:
        if not resume_file.filename:
            raise ValueError("Resume filename is missing.")
        if Path(resume_file.filename).suffix.lower() != ".pdf":
            raise ValueError("Only PDF resumes are supported.")
        if not job_description or not job_description.strip():
            raise ValueError("Job description cannot be empty.")

        analysis_id = uuid4().hex
        saved_path = await self._save_upload(resume_file, analysis_id)

        try:
            parsed_resume = self.resume_parser.parse_pdf(saved_path)
        finally:
            self._safe_delete(saved_path)

        self.vector_store.index_resume_chunks(analysis_id=analysis_id, chunks=parsed_resume.chunks)

        matching = self.matching_service.score_resume(
            resume_text=parsed_resume.cleaned_text,
            job_description=job_description,
            resume_skills=parsed_resume.skills,
        )

        resolved_top_k = max(1, min(top_k or self.settings.top_k, 10))
        section_hits = self.vector_store.query_resume_chunks(
            analysis_id=analysis_id,
            query=job_description,
            top_k=resolved_top_k,
        )
        if not section_hits:
            section_hits = self._fallback_section_hits(
                chunks=parsed_resume.chunks,
                job_description=job_description,
                top_k=resolved_top_k,
            )

        top_sections = [
            SectionMatch(
                text=item["text"][:600],
                score=float(item["score"]),
                metadata=item.get("metadata", {}),
            )
            for item in section_hits
        ]

        feedback = await self._generate_feedback_with_timeout(
            job_description=job_description,
            resume_text=parsed_resume.cleaned_text,
            matched_skills=matching.matched_skills,
            missing_skills=matching.missing_skills,
            section_matches=section_hits,
        )

        return AnalyzeResponse(
            analysis_id=analysis_id,
            candidate=CandidateInfo(
                name=parsed_resume.name,
                email=parsed_resume.email,
                phone=parsed_resume.phone,
                skills=parsed_resume.skills,
            ),
            semantic_score=matching.semantic_score,
            skill_overlap_score=matching.skill_overlap_score,
            match_score=matching.match_score,
            matched_skills=matching.matched_skills,
            missing_skills=matching.missing_skills,
            top_matching_sections=top_sections,
            feedback=feedback,
        )

    async def _save_upload(self, resume_file: UploadFile, analysis_id: str) -> Path:
        extension = Path(resume_file.filename or "resume.pdf").suffix.lower() or ".pdf"
        target_path = Path(self.settings.upload_dir) / f"{analysis_id}{extension}"
        file_bytes = await resume_file.read()
        target_path.write_bytes(file_bytes)
        return target_path

    async def _generate_feedback_with_timeout(
        self,
        job_description: str,
        resume_text: str,
        matched_skills: list[str],
        missing_skills: list[str],
        section_matches: list[dict],
    ):
        """Prevent long-running local LLM calls from blocking the full API response."""
        try:
            return await asyncio.wait_for(
                asyncio.to_thread(
                    self.feedback_service.generate_feedback,
                    job_description,
                    resume_text,
                    matched_skills,
                    missing_skills,
                    section_matches,
                ),
                timeout=self.feedback_timeout_seconds,
            )
        except asyncio.TimeoutError:
            logger.warning(
                "Feedback generation exceeded %ss; returning fallback feedback.",
                self.feedback_timeout_seconds,
            )
            return self.feedback_service.generate_fallback_feedback(matched_skills, missing_skills)

    @staticmethod
    def _safe_delete(path: Path) -> None:
        try:
            if path.exists():
                path.unlink()
        except Exception as exc:
            logger.warning("Failed to remove temporary file %s: %s", path, exc)

    @staticmethod
    def _fallback_section_hits(
        chunks: list[str],
        job_description: str,
        top_k: int,
    ) -> list[dict]:
        """Fallback section ranking when vector retrieval is unavailable."""
        jd_skills = set(extract_skills(job_description))
        if not chunks:
            return []

        scored: list[tuple[float, str]] = []
        for chunk in chunks:
            chunk_skills = set(extract_skills(chunk))
            if jd_skills:
                overlap = len(chunk_skills.intersection(jd_skills))
                score = (overlap / max(1, len(jd_skills))) * 100.0
            else:
                score = min(100.0, max(20.0, len(chunk) / 10.0))
            scored.append((round(score, 2), chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {"text": chunk, "score": score, "metadata": {"source": "fallback"}}
            for score, chunk in scored[:top_k]
        ]
