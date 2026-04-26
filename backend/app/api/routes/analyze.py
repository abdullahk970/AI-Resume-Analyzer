import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.schemas.analyze import AnalyzeResponse
from app.services.analyzer_service import AnalyzerService
from app.services.dependencies import get_analyzer_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    resume: UploadFile = File(..., description="PDF resume file"),
    job_description: str = Form(..., description="Target job description"),
    top_k: int = Form(default=5),
    analyzer: AnalyzerService = Depends(get_analyzer_service),
) -> AnalyzeResponse:
    try:
        return await analyzer.analyze_resume(
            resume_file=resume,
            job_description=job_description,
            top_k=top_k,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected analysis failure")
        raise HTTPException(
            status_code=500,
            detail=(
                "Resume analysis failed unexpectedly. "
                f"Root cause: {str(exc) or exc.__class__.__name__}. "
                "If this references Ollama/model availability, run `ollama list` and verify configured models."
            ),
        ) from exc
