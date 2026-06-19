"""
FastAPI main application — Smart Resume Screening System.
Serves the REST API and static frontend.
"""
import os
import logging
import asyncio
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from models import ScreeningResponse, ResumeResult, HealthResponse
from resume_parser import parse_resume
from jd_parser import parse_job_description
from matcher import (
    compute_semantic_similarity,
    compute_skill_match,
    compute_experience_match,
    compute_education_match,
    get_semantic_model,
)
from scorer import calculate_score, generate_explanation
from jd_parser import extract_skills_from_text  # reuse for resume skills

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-load the heavy ML model on startup to avoid first-request latency."""
    logger.info("Starting Smart Resume Screening System...")
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, get_semantic_model)
    logger.info("All models loaded. Ready to serve.")
    yield
    logger.info("Shutting down.")


# ─── App Init ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Smart Resume Screening System",
    description="AI-powered resume screening with semantic + structural analysis.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Static Files (Frontend) ─────────────────────────────────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/", response_class=FileResponse, tags=["UI"])
async def serve_frontend():
    """Serve the frontend UI."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({"message": "Smart Resume Screening API is running. Use /api/screen to screen resumes."})


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    model = get_semantic_model()
    return HealthResponse(
        status="healthy",
        models_loaded=model is not None,
        version="1.0.0"
    )


@app.post("/api/screen", response_model=ScreeningResponse, tags=["Screening"])
async def screen_resumes(
    job_description: str = Form(..., description="Full job description text"),
    resumes: List[UploadFile] = File(..., description="Resume files (PDF/DOCX/TXT)"),
):
    """
    Screen multiple resumes against a Job Description.

    - Accepts PDF, DOCX, TXT resumes
    - Returns ranked results with scores, skill breakdown, and explanation
    - Uses semantic + structural dual-layer analysis
    - Strict anti-inflation scoring
    """
    if len(job_description.strip()) < 50:
        raise HTTPException(status_code=400, detail="Job description is too short. Please provide a detailed JD.")

    if not resumes:
        raise HTTPException(status_code=400, detail="No resume files provided.")

    if len(resumes) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 resumes can be screened at once.")

    # ── Step 1: Parse the Job Description ──────────────────────────────────
    logger.info(f"Parsing JD ({len(job_description)} chars)...")
    jd_data = parse_job_description(job_description)
    logger.info(f"JD parsed: title='{jd_data['job_title']}', skills={len(jd_data['all_skills'])}")

    if not jd_data["all_skills"]:
        logger.warning("No skills extracted from JD — results may be less accurate.")

    # ── Step 2: Process each resume ────────────────────────────────────────
    results: List[ResumeResult] = []

    for resume_file in resumes:
        filename = resume_file.filename or "unknown.pdf"
        logger.info(f"Processing resume: {filename}")

        try:
            file_bytes = await resume_file.read()

            # Validate file size (max 5MB)
            if len(file_bytes) > 5 * 1024 * 1024:
                results.append(_error_result(filename, "File too large (max 5MB)."))
                continue

            # Validate file type
            allowed_ext = {'.pdf', '.docx', '.txt'}
            file_ext = os.path.splitext(filename.lower())[1]
            if file_ext not in allowed_ext:
                results.append(_error_result(filename, f"Unsupported file type: {file_ext}"))
                continue

            # Parse resume
            resume_data = parse_resume(filename, file_bytes)

            if resume_data["parse_error"] or not resume_data["clean_text"].strip():
                result = _build_result(
                    filename=filename,
                    candidate_name=resume_data.get("candidate_name", "Unknown"),
                    is_empty=True,
                    jd_data=jd_data,
                    resume_data=resume_data,
                )
                results.append(result)
                continue

            # Full analysis
            result = await _analyze_resume(filename, resume_data, jd_data)
            results.append(result)

        except Exception as e:
            logger.error(f"Error processing {filename}: {e}", exc_info=True)
            results.append(_error_result(filename, f"Processing error: {str(e)}"))

    # ── Step 3: Sort by overall score (descending) ─────────────────────────
    results.sort(key=lambda r: r.overall_score, reverse=True)

    # ── Step 4: Build summary ──────────────────────────────────────────────
    summary = _build_screening_summary(results)

    return ScreeningResponse(
        total_resumes=len(results),
        job_title=jd_data["job_title"],
        required_experience=jd_data["required_experience_text"],
        key_skills_from_jd=jd_data["all_skills"][:20],  # Top 20
        results=results,
        screening_summary=summary,
    )


# ─── Helper Functions ─────────────────────────────────────────────────────────

async def _analyze_resume(filename: str, resume_data: dict, jd_data: dict) -> ResumeResult:
    """Run full analysis pipeline for a single resume."""
    loop = asyncio.get_event_loop()

    resume_text = resume_data["clean_text"]
    jd_text = jd_data["raw_text"]

    # 1. Semantic similarity (run in executor to avoid blocking)
    semantic_sim = await loop.run_in_executor(
        None, compute_semantic_similarity, jd_text, resume_text
    )

    # 2. Extract resume skills
    resume_skills = extract_skills_from_text(resume_text)

    # 3. Skill matching
    skill_match = compute_skill_match(
        jd_skills=jd_data["all_skills"],
        resume_skills=resume_skills,
        required_skills=jd_data["required_skills"],
    )

    # 4. Experience matching
    exp_match = compute_experience_match(
        resume_years=resume_data.get("experience_years"),
        jd_min_years=jd_data.get("min_experience_years"),
        jd_max_years=jd_data.get("max_experience_years"),
    )

    # 5. Education matching
    edu_match = compute_education_match(
        resume_education=resume_data.get("education"),
        jd_text=jd_text,
    )

    # 6. Calculate final score
    scores = calculate_score(
        semantic_similarity=semantic_sim,
        skill_match_ratio=skill_match["match_ratio"],
        experience_match=exp_match,
        education_match=edu_match,
        critical_missing_count=skill_match["critical_miss_count"],
        total_jd_skills=skill_match["total_jd_skills"],
        is_empty_resume=False,
    )

    # 7. Generate explanation
    explanation = generate_explanation(
        grade=scores["grade"],
        semantic_score=scores["semantic_score"],
        skill_score=scores["skill_score"],
        matched_skills=skill_match["matched_skills"],
        missing_skills=skill_match["missing_skills"],
        experience_years=resume_data.get("experience_years"),
        jd_min_exp=jd_data.get("min_experience_years"),
        penalty_applied=scores["penalty_applied"],
        penalty_reason=scores.get("penalty_reason"),
        candidate_name=resume_data.get("candidate_name", "Candidate"),
    )

    return ResumeResult(
        filename=filename,
        candidate_name=resume_data.get("candidate_name", "Unknown"),
        overall_score=scores["overall_score"],
        semantic_score=scores["semantic_score"],
        skill_score=scores["skill_score"],
        experience_score=scores["experience_score"],
        education_score=scores["education_score"],
        matched_skills=skill_match["matched_skills"],
        missing_skills=skill_match["missing_skills"],
        extra_skills=skill_match["extra_skills"][:10],  # Limit to 10
        experience_years=resume_data.get("experience_years"),
        education=resume_data.get("education"),
        explanation=explanation,
        grade=scores["grade"],
        penalty_applied=scores["penalty_applied"],
        penalty_reason=scores.get("penalty_reason"),
    )


def _build_result(filename, candidate_name, is_empty, jd_data, resume_data) -> ResumeResult:
    """Build a result for empty/unparseable resumes."""
    scores = calculate_score(
        semantic_similarity=0, skill_match_ratio=0,
        experience_match=0, education_match=0,
        critical_missing_count=len(jd_data["required_skills"]),
        total_jd_skills=len(jd_data["all_skills"]),
        is_empty_resume=True,
    )
    return ResumeResult(
        filename=filename,
        candidate_name=candidate_name,
        overall_score=scores["overall_score"],
        semantic_score=0, skill_score=0, experience_score=0, education_score=0,
        matched_skills=[], missing_skills=jd_data["all_skills"][:10], extra_skills=[],
        explanation="Resume could not be parsed or contains no readable text. Please upload a text-based PDF or DOCX.",
        grade="Not Suitable",
        penalty_applied=True,
        penalty_reason="Empty or unreadable resume.",
    )


def _error_result(filename: str, reason: str) -> ResumeResult:
    """Build an error result."""
    return ResumeResult(
        filename=filename,
        candidate_name="Unknown",
        overall_score=0,
        semantic_score=0, skill_score=0, experience_score=0, education_score=0,
        matched_skills=[], missing_skills=[], extra_skills=[],
        explanation=f"Error processing this resume: {reason}",
        grade="Not Suitable",
        penalty_applied=True,
        penalty_reason=reason,
    )


def _build_screening_summary(results: List[ResumeResult]) -> str:
    """Generate a brief screening summary."""
    total = len(results)
    excellent = sum(1 for r in results if r.grade == "Excellent Match")
    good = sum(1 for r in results if r.grade == "Good Match")
    average = sum(1 for r in results if r.grade == "Average Match")
    poor = sum(1 for r in results if r.grade in ("Weak Match", "Not Suitable"))

    top = results[0] if results else None
    top_info = f" Top candidate: {top.candidate_name} ({top.overall_score:.0f}%)." if top else ""

    return (
        f"Screened {total} resume(s). "
        f"Excellent: {excellent} | Good: {good} | Average: {average} | Poor/Not Suitable: {poor}."
        f"{top_info}"
    )


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
