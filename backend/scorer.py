"""
Scoring engine — strict, weighted, anti-inflation scoring.
Combines all matching dimensions into a final honest score.
"""
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)

# Scoring weights (must sum to 1.0)
WEIGHTS = {
    "semantic": 0.35,
    "skill": 0.40,
    "experience": 0.15,
    "education": 0.10,
}

# Anti-inflation penalty thresholds
SEMANTIC_LOW_THRESHOLD = 0.25    # Below this → cap overall score
SEMANTIC_LOW_CAP = 42.0          # Cap when semantic is too low (irrelevant resume)
CRITICAL_SKILL_PENALTY = 12.0    # Deducted per batch of missing critical skills
MAX_CRITICAL_PENALTY = 25.0      # Maximum total critical skill penalty
SKILL_RATIO_HARD_FLOOR = 0.15    # If < 15% skills match → hard penalty
EMPTY_RESUME_CAP = 20.0          # Score cap for empty/unparseable resumes


def calculate_score(
    semantic_similarity: float,       # 0-1
    skill_match_ratio: float,         # 0-1 (weighted)
    experience_match: float,          # 0-1
    education_match: float,           # 0-1
    critical_missing_count: int,      # Number of critical skills missing
    total_jd_skills: int,             # Total skills in JD
    is_empty_resume: bool = False,
) -> Dict:
    """
    Compute the final weighted score with anti-inflation rules.

    Returns a dict with individual scores, overall score, penalties, grade.
    """
    if is_empty_resume:
        return {
            "semantic_score": 0.0,
            "skill_score": 0.0,
            "experience_score": 0.0,
            "education_score": 0.0,
            "overall_score": 10.0,
            "penalty_applied": True,
            "penalty_reason": "Resume could not be parsed or is empty.",
            "grade": "Not Suitable",
        }

    # Convert 0-1 to 0-100
    semantic_score = round(semantic_similarity * 100, 2)
    skill_score = round(skill_match_ratio * 100, 2)
    experience_score = round(experience_match * 100, 2)
    education_score = round(education_match * 100, 2)

    # Weighted base score
    base_score = (
        semantic_similarity * WEIGHTS["semantic"] +
        skill_match_ratio * WEIGHTS["skill"] +
        experience_match * WEIGHTS["experience"] +
        education_match * WEIGHTS["education"]
    ) * 100

    penalty_applied = False
    penalty_reason = None
    total_penalty = 0.0

    # ─── Anti-Inflation Rule 1: Semantic too low → irrelevant resume ───
    if semantic_similarity < SEMANTIC_LOW_THRESHOLD:
        if base_score > SEMANTIC_LOW_CAP:
            total_penalty += (base_score - SEMANTIC_LOW_CAP)
            penalty_applied = True
            penalty_reason = (
                f"Semantic similarity too low ({semantic_score:.1f}%) — "
                "resume content is not contextually relevant to this JD."
            )

    # ─── Anti-Inflation Rule 2: Critical skills missing ───
    if critical_missing_count > 0 and total_jd_skills > 0:
        # Penalty scales with how many critical skills are missing
        critical_penalty_ratio = min(critical_missing_count / max(total_jd_skills, 1), 1.0)
        critical_penalty = critical_penalty_ratio * MAX_CRITICAL_PENALTY

        if critical_penalty > 3.0:  # Only apply if meaningful
            total_penalty += critical_penalty
            penalty_applied = True
            existing_reason = penalty_reason or ""
            penalty_reason = (
                (existing_reason + " | " if existing_reason else "") +
                f"Missing {critical_missing_count} critical required skill(s)."
            )

    # ─── Anti-Inflation Rule 3: Very low skill match ratio ───
    if skill_match_ratio < SKILL_RATIO_HARD_FLOOR and total_jd_skills >= 5:
        skill_floor_penalty = (SKILL_RATIO_HARD_FLOOR - skill_match_ratio) * 100 * 0.5
        total_penalty += skill_floor_penalty
        penalty_applied = True
        existing_reason = penalty_reason or ""
        penalty_reason = (
            (existing_reason + " | " if existing_reason else "") +
            f"Very low skill coverage ({skill_score:.1f}%) against JD requirements."
        )

    # Apply total penalty
    final_score = base_score - total_penalty

    # Hard floor: no score below 5 (something was parsed)
    final_score = max(final_score, 5.0)
    final_score = min(final_score, 100.0)
    final_score = round(final_score, 1)

    grade = get_grade(final_score)

    return {
        "semantic_score": semantic_score,
        "skill_score": skill_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "overall_score": final_score,
        "penalty_applied": penalty_applied,
        "penalty_reason": penalty_reason,
        "grade": grade,
    }


def get_grade(score: float) -> str:
    """Convert numeric score to a descriptive grade."""
    if score >= 80:
        return "Excellent Match"
    elif score >= 65:
        return "Good Match"
    elif score >= 50:
        return "Average Match"
    elif score >= 35:
        return "Weak Match"
    else:
        return "Not Suitable"


def generate_explanation(
    grade: str,
    semantic_score: float,
    skill_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    experience_years: Optional[float],
    jd_min_exp: Optional[float],
    penalty_applied: bool,
    penalty_reason: Optional[str],
    candidate_name: str,
) -> str:
    """
    Generate a 2-3 line honest explanation of the match quality.
    """
    lines = []

    # Line 1: Overall assessment
    if grade == "Excellent Match":
        lines.append(
            f"{candidate_name} is a strong fit with {semantic_score:.0f}% contextual alignment "
            f"and matches {len(matched_skills)} of the required skills including "
            f"{', '.join(matched_skills[:3])}{'...' if len(matched_skills) > 3 else ''}."
        )
    elif grade == "Good Match":
        lines.append(
            f"{candidate_name} shows solid alignment with the JD ({semantic_score:.0f}% semantic match) "
            f"and covers key skills like {', '.join(matched_skills[:3]) if matched_skills else 'several relevant areas'}."
        )
    elif grade == "Average Match":
        lines.append(
            f"{candidate_name} has partial overlap with this role — "
            f"matches {len(matched_skills)} skills but lacks {len(missing_skills)} required competencies."
        )
    elif grade == "Weak Match":
        lines.append(
            f"{candidate_name}'s profile has limited alignment with this JD "
            f"(only {skill_score:.0f}% skill coverage). "
            f"Critical gaps include: {', '.join(missing_skills[:3]) if missing_skills else 'core domain skills'}."
        )
    else:
        lines.append(
            f"{candidate_name} does not appear to be a suitable candidate for this role — "
            f"semantic alignment is very low ({semantic_score:.0f}%) with major skill gaps."
        )

    # Line 2: Specific gaps or highlights
    if missing_skills:
        top_missing = missing_skills[:4]
        lines.append(
            f"Key missing skills: {', '.join(top_missing)}"
            f"{'...' if len(missing_skills) > 4 else ''}."
        )
    elif matched_skills and grade in ("Excellent Match", "Good Match"):
        lines.append(
            f"Strong coverage across: {', '.join(matched_skills[:5])}."
        )

    # Line 3: Experience note
    if experience_years is not None and jd_min_exp is not None:
        if experience_years < jd_min_exp:
            lines.append(
                f"Experience gap: {experience_years:.1f} years detected vs {jd_min_exp:.0f}+ years required."
            )
        else:
            lines.append(
                f"Experience level ({experience_years:.1f} years) meets the JD requirement."
            )
    elif penalty_applied and penalty_reason:
        lines.append(f"Note: {penalty_reason.split('|')[0].strip()}")

    return " ".join(lines)
