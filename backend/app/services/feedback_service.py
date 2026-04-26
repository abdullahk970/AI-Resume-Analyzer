import json
import logging
import re
from typing import Any

from langchain_ollama import ChatOllama

from app.schemas.analyze import FeedbackResponse

logger = logging.getLogger(__name__)


class FeedbackService:
    """Generate concise interview-focused feedback from match results."""

    def __init__(self, base_url: str, model: str) -> None:
        self._llm = ChatOllama(
            model=model,
            base_url=base_url,
            temperature=0.2,
        )

    def generate_feedback(
        self,
        job_description: str,
        resume_text: str,
        matched_skills: list[str],
        missing_skills: list[str],
        section_matches: list[dict[str, Any]],
    ) -> FeedbackResponse:
        prompt = self._build_prompt(
            job_description=job_description,
            resume_text=resume_text,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            section_matches=section_matches,
        )

        try:
            response = self._llm.invoke(prompt)
            payload = response.content if hasattr(response, "content") else str(response)
            return self._parse_feedback(payload)
        except Exception as exc:
            logger.warning("Feedback generation fallback triggered: %s", exc)
            return self._fallback_feedback(matched_skills, missing_skills)

    def generate_fallback_feedback(
        self,
        matched_skills: list[str],
        missing_skills: list[str],
    ) -> FeedbackResponse:
        """Expose deterministic fallback feedback when LLM calls are slow/unavailable."""
        return self._fallback_feedback(matched_skills, missing_skills)

    @staticmethod
    def _build_prompt(
        job_description: str,
        resume_text: str,
        matched_skills: list[str],
        missing_skills: list[str],
        section_matches: list[dict[str, Any]],
    ) -> str:
        top_sections = "\n".join(
            f"- Score {item.get('score', 0)}: {str(item.get('text', ''))[:220]}"
            for item in section_matches[:5]
        )

        return (
            "You are an ATS-style hiring assistant. Evaluate this candidate briefly and practically. "
            "Return strict JSON with keys: strengths (array), gaps (array), "
            "recommendations (array), overall_assessment (string).\n\n"
            f"Job Description:\n{job_description}\n\n"
            f"Resume (truncated):\n{resume_text[:3500]}\n\n"
            f"Matched skills: {matched_skills}\n"
            f"Missing skills: {missing_skills}\n"
            f"Top matching sections:\n{top_sections}\n"
        )

    def _parse_feedback(self, payload: Any) -> FeedbackResponse:
        if isinstance(payload, list):
            payload = "\n".join(str(part) for part in payload)

        text_payload = str(payload)
        json_match = re.search(r"\{.*\}", text_payload, flags=re.DOTALL)
        if not json_match:
            raise ValueError("Model response did not contain valid JSON.")

        parsed = json.loads(json_match.group(0))
        return FeedbackResponse(
            strengths=self._ensure_list(parsed.get("strengths")),
            gaps=self._ensure_list(parsed.get("gaps")),
            recommendations=self._ensure_list(parsed.get("recommendations")),
            overall_assessment=str(
                parsed.get("overall_assessment")
                or "Resume analyzed successfully, but assessment text was unavailable."
            ),
        )

    @staticmethod
    def _ensure_list(value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        return [str(value)]

    @staticmethod
    def _fallback_feedback(matched_skills: list[str], missing_skills: list[str]) -> FeedbackResponse:
        strengths = (
            [f"Strong alignment with {', '.join(matched_skills[:4])}."]
            if matched_skills
            else ["Resume includes relevant experience but needs deeper role alignment."]
        )
        gaps = (
            [f"Missing or weak evidence for {', '.join(missing_skills[:5])}."]
            if missing_skills
            else ["No major skill gaps were detected from keyword matching."]
        )
        recommendations = [
            "Quantify impact with measurable outcomes in each project bullet.",
            "Add role-specific keywords from the job description to improve ATS retrieval.",
            "Place the most relevant projects and tools in the top half of the resume.",
        ]

        return FeedbackResponse(
            strengths=strengths,
            gaps=gaps,
            recommendations=recommendations,
            overall_assessment="Candidate shows partial alignment; targeted resume edits could raise the match score.",
        )
