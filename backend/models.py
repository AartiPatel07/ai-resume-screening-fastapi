"""
Pydantic models for request/response schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ResumeResult(BaseModel):
    filename: str = Field(..., description="Resume file name")
    candidate_name: str = Field(default="Unknown", description="Extracted candidate name")
    overall_score: float = Field(..., ge=0, le=100, description="Overall match score 0-100")
    semantic_score: float = Field(..., ge=0, le=100, description="Semantic similarity score")
    skill_score: float = Field(..., ge=0, le=100, description="Skill match score")
    experience_score: float = Field(..., ge=0, le=100, description="Experience match score")
    education_score: float = Field(..., ge=0, le=100, description="Education match score")
    matched_skills: List[str] = Field(default_factory=list, description="Skills found in both JD and resume")
    missing_skills: List[str] = Field(default_factory=list, description="Required skills missing from resume")
    extra_skills: List[str] = Field(default_factory=list, description="Skills in resume not in JD")
    experience_years: Optional[float] = Field(default=None, description="Years of experience detected")
    education: Optional[str] = Field(default=None, description="Highest education detected")
    explanation: str = Field(..., description="2-3 line honest explanation of the match")
    grade: str = Field(..., description="Grade label: Excellent / Good / Average / Poor / Not Suitable")
    penalty_applied: bool = Field(default=False, description="Whether any penalty was applied")
    penalty_reason: Optional[str] = Field(default=None, description="Reason for penalty if applied")


class ScreeningRequest(BaseModel):
    job_description: str = Field(..., min_length=50, description="Full job description text")


class ScreeningResponse(BaseModel):
    total_resumes: int
    job_title: str = Field(default="Unknown Position", description="Extracted job title from JD")
    required_experience: Optional[str] = Field(default=None)
    key_skills_from_jd: List[str] = Field(default_factory=list)
    results: List[ResumeResult]
    screening_summary: str


class HealthResponse(BaseModel):
    status: str
    models_loaded: bool
    version: str
