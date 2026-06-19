"""
Core matching engine — dual-layer: semantic (sentence-transformers) + structural (TF-IDF).
Produces raw scores for each dimension before scoring.
"""
import re
import logging
from typing import List, Tuple, Dict, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skill_taxonomy import normalize_skill, EDUCATION_HIERARCHY, CS_FIELDS

logger = logging.getLogger(__name__)

# Global sentence transformer model (loaded once)
_semantic_model = None


def get_semantic_model():
    """Lazy-load the sentence transformer model."""
    global _semantic_model
    if _semantic_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("Loading sentence-transformers model (all-MiniLM-L6-v2)...")
            _semantic_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Sentence transformer model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load sentence transformer: {e}")
            _semantic_model = None
    return _semantic_model


def compute_semantic_similarity(jd_text: str, resume_text: str) -> float:
    """
    Compute semantic similarity between JD and resume using sentence embeddings.
    Falls back to TF-IDF cosine similarity if model unavailable.
    Returns a float between 0 and 1.
    """
    model = get_semantic_model()

    if model is not None:
        try:
            # Use chunked approach for long texts (model has token limit)
            jd_chunk = jd_text[:2000]
            resume_chunk = resume_text[:3000]

            embeddings = model.encode([jd_chunk, resume_chunk], convert_to_numpy=True)
            sim = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return float(np.clip(sim, 0, 1))
        except Exception as e:
            logger.warning(f"Semantic model error, falling back to TF-IDF: {e}")

    # Fallback: TF-IDF cosine similarity
    return compute_tfidf_similarity(jd_text, resume_text)


def compute_tfidf_similarity(jd_text: str, resume_text: str) -> float:
    """TF-IDF based cosine similarity as fallback."""
    try:
        vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=5000
        )
        tfidf_matrix = vectorizer.fit_transform([jd_text, resume_text])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(np.clip(sim, 0, 1))
    except Exception as e:
        logger.error(f"TF-IDF error: {e}")
        return 0.0


def compute_skill_match(
    jd_skills: List[str],
    resume_skills: List[str],
    required_skills: List[str],
) -> Dict:
    """
    Compute skill matching scores with detailed breakdown.

    Returns:
        matched_skills: skills present in both JD and resume
        missing_skills: JD skills not found in resume
        extra_skills: resume skills not in JD
        match_ratio: 0-1 ratio of matched/total_jd_skills
        critical_missing: required skills (not preferred) that are missing
        critical_miss_count: number of critical missing skills
    """
    jd_set = set(normalize_skill(s) for s in jd_skills)
    resume_set = set(normalize_skill(s) for s in resume_skills)
    required_set = set(normalize_skill(s) for s in required_skills)

    matched = sorted(list(jd_set & resume_set))
    missing = sorted(list(jd_set - resume_set))
    extra = sorted(list(resume_set - jd_set))
    critical_missing = sorted(list(required_set - resume_set))

    # Weighted match ratio: required skills count double
    if not jd_set:
        match_ratio = 0.0
    else:
        required_matched = len(required_set & resume_set)
        preferred_set = jd_set - required_set
        preferred_matched = len(preferred_set & resume_set)

        # Weight: required = 2x, preferred = 1x
        weighted_matched = (required_matched * 2) + preferred_matched
        weighted_total = (len(required_set) * 2) + len(preferred_set)

        match_ratio = weighted_matched / weighted_total if weighted_total > 0 else 0.0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "match_ratio": float(np.clip(match_ratio, 0, 1)),
        "critical_missing": critical_missing,
        "critical_miss_count": len(critical_missing),
        "total_jd_skills": len(jd_set),
        "total_matched": len(matched),
    }


def compute_experience_match(
    resume_years: Optional[float],
    jd_min_years: Optional[float],
    jd_max_years: Optional[float],
) -> float:
    """
    Compute experience match score (0-1).

    Logic:
    - No JD requirement → neutral (0.7)
    - No resume years detected → penalty (0.4)
    - Within range → 1.0
    - Slightly below (within 1 year) → 0.75
    - Significantly below → proportional penalty
    - Over-qualified by >5 years → slight deduction (0.85)
    """
    if jd_min_years is None:
        # No experience requirement specified in JD
        if resume_years is None:
            return 0.6
        return 0.75  # Can't penalize if JD didn't specify

    if resume_years is None:
        return 0.4  # Can't verify experience

    effective_min = jd_min_years
    effective_max = jd_max_years if jd_max_years else jd_min_years + 3

    if effective_min <= resume_years <= effective_max + 2:
        return 1.0
    elif resume_years < effective_min:
        gap = effective_min - resume_years
        if gap <= 1.0:
            return 0.8  # Slightly under, acceptable
        elif gap <= 2.0:
            return 0.6
        else:
            # Severely under-qualified
            ratio = resume_years / effective_min
            return float(np.clip(ratio * 0.5, 0.1, 0.5))
    else:
        # Over-qualified
        excess = resume_years - (effective_max + 2)
        if excess <= 3:
            return 0.9  # Mildly over-qualified, still fine
        return 0.8  # Very over-qualified, may not accept the role


def compute_education_match(
    resume_education: Optional[str],
    jd_text: str,
) -> float:
    """
    Compute education relevance score (0-1).
    Checks if degree is mentioned in JD requirements and field relevance.
    """
    jd_lower = jd_text.lower()

    # Check if JD requires a specific degree
    jd_requires_degree = any(word in jd_lower for word in [
        'bachelor', 'master', 'phd', 'degree', 'btech', 'mtech', 'b.e', 'm.e',
        'graduate', 'postgraduate', 'education'
    ])

    if not jd_requires_degree:
        return 0.8  # No education requirement, neutral score

    if resume_education is None:
        return 0.5  # Could not detect education

    # Check degree level from JD
    jd_requires_masters = any(word in jd_lower for word in ['master', 'mtech', 'm.sc', 'postgraduate'])
    jd_requires_phd = any(word in jd_lower for word in ['phd', 'doctorate', 'doctoral'])

    resume_level = EDUCATION_HIERARCHY.get(resume_education.lower(), 0)

    if jd_requires_phd:
        if resume_level >= 5:
            return 1.0
        elif resume_level >= 4:
            return 0.75
        else:
            return 0.5

    if jd_requires_masters:
        if resume_level >= 4:
            return 1.0
        elif resume_level >= 3:
            return 0.75
        else:
            return 0.5

    # Bachelors or general requirement
    if resume_level >= 3:
        return 1.0
    elif resume_level >= 2:
        return 0.75
    else:
        return 0.5
