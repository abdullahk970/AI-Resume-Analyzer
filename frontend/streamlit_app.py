import os
from typing import Any

import requests
from requests import exceptions as req_exceptions
import streamlit as st

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&family=Space+Grotesk:wght@500;700&display=swap');

    :root {
        --bg-soft: #f3f7f4;
        --bg-card: #ffffff;
        --ink-main: #1e2a24;
        --ink-muted: #4f6358;
        --brand-primary: #0f766e;
        --brand-accent: #f97316;
        --border-soft: #dde8e1;
    }

    .stApp {
        background:
            radial-gradient(circle at 90% 10%, #d7f3e8 0%, rgba(215,243,232,0) 45%),
            radial-gradient(circle at 5% 90%, #ffe7cc 0%, rgba(255,231,204,0) 35%),
            var(--bg-soft);
        color: var(--ink-main);
        font-family: 'Manrope', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif;
        letter-spacing: -0.02em;
    }

    .score-card {
        background: var(--bg-card);
        border: 1px solid var(--border-soft);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        box-shadow: 0 10px 24px rgba(20, 40, 30, 0.06);
    }

    .pill {
        display: inline-block;
        border-radius: 999px;
        padding: 0.25rem 0.65rem;
        margin: 0.2rem 0.22rem 0.2rem 0;
        border: 1px solid var(--border-soft);
        background: #f8fbf9;
        font-size: 0.82rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULT_ENDPOINT = os.getenv("RESUME_ANALYZER_API", "http://localhost:8000/api/v1/analyze")
DEFAULT_READ_TIMEOUT_SECONDS = int(os.getenv("RESUME_ANALYZER_READ_TIMEOUT", "600"))


def score_color(score: float) -> str:
    if score >= 80:
        return "#0f766e"
    if score >= 60:
        return "#b45309"
    return "#b91c1c"


def render_skill_pills(skills: list[str], empty_message: str) -> None:
    if not skills:
        st.caption(empty_message)
        return

    pills = "".join(f"<span class='pill'>{skill}</span>" for skill in skills)
    st.markdown(pills, unsafe_allow_html=True)


def post_analysis(
    endpoint: str,
    pdf_file: Any,
    jd_text: str,
    top_k: int,
    read_timeout_seconds: int,
) -> dict[str, Any]:
    files = {
        "resume": (
            pdf_file.name,
            pdf_file.getvalue(),
            "application/pdf",
        )
    }
    data = {
        "job_description": jd_text,
        "top_k": str(top_k),
    }

    response = requests.post(
        endpoint,
        files=files,
        data=data,
        timeout=(10, read_timeout_seconds),
    )
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text
        raise RuntimeError(f"API error ({response.status_code}): {detail}")

    return response.json()


with st.sidebar:
    st.header("Runtime Settings")
    endpoint = st.text_input("FastAPI /analyze URL", value=DEFAULT_ENDPOINT)
    top_k = st.slider("Top matching sections", min_value=1, max_value=10, value=5)
    read_timeout_seconds = st.number_input(
        "API read timeout (seconds)",
        min_value=60,
        max_value=1800,
        value=DEFAULT_READ_TIMEOUT_SECONDS,
        step=30,
    )

    st.markdown("---")
    st.caption("Recommended local models")
    st.caption("Embeddings: all-minilm:latest")
    st.caption("Feedback LLM: phi:latest")

st.title("AI Resume Analyzer")
st.write(
    "Upload a PDF resume, paste a job description, and get a semantic match score plus practical AI feedback."
)

left_col, right_col = st.columns([1, 1], gap="large")

with left_col:
    st.subheader("1) Upload Resume")
    uploaded_resume = st.file_uploader("PDF file", type=["pdf"], label_visibility="collapsed")

with right_col:
    st.subheader("2) Paste Job Description")
    job_description = st.text_area(
        "Job description",
        placeholder="Paste role responsibilities, required skills, and qualifications here...",
        height=220,
        label_visibility="collapsed",
    )

analyze_clicked = st.button("Analyze Resume", type="primary", use_container_width=True)

if analyze_clicked:
    if uploaded_resume is None:
        st.error("Please upload a PDF resume first.")
    elif not job_description.strip():
        st.error("Please enter a job description.")
    else:
        with st.spinner("Running resume analysis with local Ollama models..."):
            try:
                result = post_analysis(
                    endpoint,
                    uploaded_resume,
                    job_description,
                    top_k,
                    int(read_timeout_seconds),
                )
                st.session_state["analysis_result"] = result
            except req_exceptions.Timeout:
                st.error(
                    "The request timed out. Backend may still be computing embeddings/LLM output. "
                    "Try again, increase timeout in the sidebar, and ensure Ollama is running."
                )
            except req_exceptions.ConnectionError:
                st.error(
                    "Could not connect to FastAPI server. Start backend first and verify the API URL."
                )
            except Exception as exc:
                st.error(str(exc))

result = st.session_state.get("analysis_result")
if result:
    st.markdown("---")
    st.subheader("Analysis Results")

    col_a, col_b, col_c = st.columns(3)
    for col, label, value in [
        (col_a, "Match Score", result.get("match_score", 0.0)),
        (col_b, "Semantic Score", result.get("semantic_score", 0.0)),
        (col_c, "Skill Overlap", result.get("skill_overlap_score", 0.0)),
    ]:
        with col:
            color = score_color(float(value))
            st.markdown(
                (
                    "<div class='score-card'>"
                    f"<div style='font-size:0.9rem;color:#5f7667'>{label}</div>"
                    f"<div style='font-size:2rem;font-weight:800;color:{color}'>{value:.2f}%</div>"
                    "</div>"
                ),
                unsafe_allow_html=True,
            )

    st.markdown("### Candidate Snapshot")
    candidate = result.get("candidate", {})
    snap_1, snap_2, snap_3 = st.columns(3)
    snap_1.text_input("Name", value=candidate.get("name") or "Not detected", disabled=True)
    snap_2.text_input("Email", value=candidate.get("email") or "Not detected", disabled=True)
    snap_3.text_input("Phone", value=candidate.get("phone") or "Not detected", disabled=True)

    skills_col, missing_col = st.columns(2)
    with skills_col:
        st.markdown("#### Matched Skills")
        render_skill_pills(result.get("matched_skills", []), "No direct skill matches detected.")

    with missing_col:
        st.markdown("#### Missing Skills")
        render_skill_pills(result.get("missing_skills", []), "No significant missing skills detected.")

    st.markdown("### AI Feedback")
    feedback = result.get("feedback", {})

    fb_col_1, fb_col_2 = st.columns(2)
    with fb_col_1:
        st.markdown("#### Strengths")
        for item in feedback.get("strengths", []):
            st.write(f"- {item}")

        st.markdown("#### Gaps")
        for item in feedback.get("gaps", []):
            st.write(f"- {item}")

    with fb_col_2:
        st.markdown("#### Recommendations")
        for item in feedback.get("recommendations", []):
            st.write(f"- {item}")

        st.markdown("#### Overall Assessment")
        st.info(feedback.get("overall_assessment", "No assessment available."))

    st.markdown("### Top Matching Resume Sections")
    for idx, section in enumerate(result.get("top_matching_sections", []), start=1):
        with st.expander(f"Section {idx} - score {section.get('score', 0):.2f}%"):
            st.write(section.get("text", ""))
