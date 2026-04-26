from dataclasses import dataclass
import logging

import numpy as np

from app.services.embedding_service import EmbeddingService
from app.utils.text import extract_skills

logger = logging.getLogger(__name__)


@dataclass
class MatchingResult:
    semantic_score: float
    skill_overlap_score: float
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    jd_skills: list[str]


class MatchingService:
    """Compute semantic and keyword-based resume matching scores."""

    def __init__(self, embedding_service: EmbeddingService) -> None:
        self.embedding_service = embedding_service

    def score_resume(self, resume_text: str, job_description: str, resume_skills: list[str]) -> MatchingResult:
        semantic_available = True
        semantic_score = 0.0

        try:
            resume_vec = np.array(self.embedding_service.embed_text(resume_text), dtype=float)
            jd_vec = np.array(self.embedding_service.embed_text(job_description), dtype=float)
            semantic_similarity = self._cosine_similarity(resume_vec, jd_vec)
            semantic_score = round(max(0.0, min(100.0, (semantic_similarity + 1.0) * 50.0)), 2)
        except Exception as exc:
            semantic_available = False
            logger.warning("Embedding-based semantic scoring unavailable: %s", exc)

        jd_skills = extract_skills(job_description)
        resume_skill_set = set(skill.lower() for skill in resume_skills)
        jd_skill_set = set(skill.lower() for skill in jd_skills)

        matched = sorted(resume_skill_set.intersection(jd_skill_set))
        missing = sorted(jd_skill_set.difference(resume_skill_set))

        if jd_skill_set:
            skill_overlap_score = round((len(matched) / len(jd_skill_set)) * 100.0, 2)
        else:
            skill_overlap_score = semantic_score if semantic_available else 0.0

        if semantic_available:
            match_score = round((0.75 * semantic_score) + (0.25 * skill_overlap_score), 2)
        else:
            # Degrade to deterministic keyword overlap when embeddings are unavailable.
            match_score = round(skill_overlap_score, 2)

        return MatchingResult(
            semantic_score=semantic_score,
            skill_overlap_score=skill_overlap_score,
            match_score=match_score,
            matched_skills=matched,
            missing_skills=missing,
            jd_skills=sorted(jd_skill_set),
        )

    @staticmethod
    def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        if vec_a.size == 0 or vec_b.size == 0:
            return 0.0
        denominator = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
        if denominator == 0:
            return 0.0
        return float(np.dot(vec_a, vec_b) / denominator)
