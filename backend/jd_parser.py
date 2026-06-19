"""
JD Parser — extracts structured requirements from Job Description text.
Identifies: job title, required skills, preferred skills, experience, education.
"""
import re
import logging
from typing import List, Optional, Dict, Tuple

from skill_taxonomy import SKILL_TAXONOMY, ALL_SKILLS, normalize_skill, EDUCATION_HIERARCHY

logger = logging.getLogger(__name__)


def extract_job_title(jd_text: str) -> str:
    """
    Extract job title from the JD.
    Looks for common patterns like "Job Title:", "Role:", or the first meaningful line.
    """
    jd_lower = jd_text.lower()

    # Pattern: "Job Title: X", "Role: X", "Position: X"
    title_patterns = [
        r'(?:job title|position|role|opening|vacancy|hiring for)\s*[:\-–]\s*(.+)',
        r'we are (?:hiring|looking) for\s+(?:a|an)?\s*(.+?)(?:\n|\.)',
        r'(?:senior|junior|lead|principal|staff)?\s*([a-zA-Z\s]+(?:engineer|developer|analyst|scientist|manager|architect|designer|consultant|specialist|lead|head|officer|director))',
    ]

    for pattern in title_patterns:
        match = re.search(pattern, jd_text, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            # Clean up
            title = re.sub(r'[^\w\s/]', '', title).strip()
            if 3 <= len(title.split()) <= 6:
                return title.title()

    # Fallback: first non-empty line that has < 8 words
    for line in jd_text.split('\n'):
        line = line.strip()
        if line and len(line.split()) <= 8 and len(line) > 5:
            return line.title()

    return "Unknown Position"


def extract_required_experience(jd_text: str) -> Optional[str]:
    """Extract experience requirement from JD."""
    patterns = [
        r'(\d+)\s*[\-–]\s*(\d+)\s*years?\s+(?:of\s+)?(?:experience|exp)',
        r'(\d+)\s*\+\s*years?\s+(?:of\s+)?(?:experience|exp)',
        r'minimum\s+(\d+)\s+years?',
        r'at\s+least\s+(\d+)\s+years?',
        r'(\d+)\s+years?\s+(?:of\s+)?(?:relevant\s+)?(?:experience|exp)',
    ]

    for pattern in patterns:
        match = re.search(pattern, jd_text, re.IGNORECASE)
        if match:
            return match.group(0).strip()

    return None


def extract_experience_years_from_jd(jd_text: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract min and max years of experience from JD.
    Returns (min_years, max_years).
    """
    range_pattern = r'(\d+)\s*[\-–]\s*(\d+)\s*years?'
    match = re.search(range_pattern, jd_text, re.IGNORECASE)
    if match:
        return float(match.group(1)), float(match.group(2))

    plus_pattern = r'(\d+)\s*\+\s*years?'
    match = re.search(plus_pattern, jd_text, re.IGNORECASE)
    if match:
        return float(match.group(1)), None

    single_pattern = r'(\d+)\s+years?\s+(?:of\s+)?(?:experience|exp)'
    match = re.search(single_pattern, jd_text, re.IGNORECASE)
    if match:
        years = float(match.group(1))
        return years, years

    return None, None


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract skills from text using multi-strategy approach:
    1. Taxonomy matching (exact + fuzzy)
    2. Section-specific extraction
    3. Multi-word skill phrases
    """
    found_skills = set()
    text_lower = text.lower()

    # Strategy 1: Direct taxonomy matching (multi-word first, then single)
    # Sort by length (longest first) to catch "machine learning" before "machine"
    all_skill_list = sorted(ALL_SKILLS, key=len, reverse=True)

    for skill in all_skill_list:
        # Use word boundary matching for single words, phrase matching for multi-word
        if ' ' in skill or '.' in skill or '/' in skill or '+' in skill:
            if skill in text_lower:
                found_skills.add(skill)
        else:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)

    # Strategy 2: Extract from "Skills:", "Technologies:", "Tools:" sections
    section_patterns = [
        r'(?:technical\s+)?skills?\s*[:\-–]\s*(.+?)(?:\n\n|\Z)',
        r'technologies?\s*[:\-–]\s*(.+?)(?:\n\n|\Z)',
        r'tools?\s+(?:and\s+technologies?)?\s*[:\-–]\s*(.+?)(?:\n\n|\Z)',
        r'tech\s+stack\s*[:\-–]\s*(.+?)(?:\n\n|\Z)',
        r'proficient\s+in\s*[:\-–]?\s*(.+?)(?:\n|\Z)',
        r'expertise\s*[:\-–]\s*(.+?)(?:\n\n|\Z)',
    ]

    for pattern in section_patterns:
        match = re.search(pattern, text_lower, re.DOTALL | re.IGNORECASE)
        if match:
            section_text = match.group(1)
            # Parse comma/bullet separated items
            items = re.split(r'[,•|/\n]', section_text)
            for item in items:
                item = item.strip().strip('•-*').strip()
                normalized = normalize_skill(item)
                if normalized in ALL_SKILLS:
                    found_skills.add(normalized)
                # Also check the original item against taxonomy
                for skill in all_skill_list:
                    if skill in item and len(skill) > 2:
                        found_skills.add(skill)

    # Normalize all found skills
    normalized_skills = set()
    for skill in found_skills:
        normalized_skills.add(normalize_skill(skill))

    return sorted(list(normalized_skills))


def classify_skills_by_priority(jd_text: str, skills: List[str]) -> Dict[str, List[str]]:
    """
    Classify JD skills into required vs preferred/nice-to-have.
    """
    required_skills = []
    preferred_skills = []

    jd_lower = jd_text.lower()

    # Find "required" and "preferred" sections
    required_section_pattern = r'(?:required|must\s+have|mandatory|essential|qualifications?)\s*[:\-–]?\s*(.*?)(?=(?:preferred|nice\s+to\s+have|good\s+to\s+have|bonus|\Z))'
    preferred_section_pattern = r'(?:preferred|nice\s+to\s+have|good\s+to\s+have|bonus|plus)\s*[:\-–]?\s*(.*?)(?=\n\n|\Z)'

    required_match = re.search(required_section_pattern, jd_lower, re.DOTALL)
    preferred_match = re.search(preferred_section_pattern, jd_lower, re.DOTALL)

    required_text = required_match.group(1) if required_match else ""
    preferred_text = preferred_match.group(1) if preferred_match else ""

    for skill in skills:
        # Check if skill appears in required section or with "must/required/mandatory" language
        skill_in_required = skill in required_text if required_text else False
        skill_in_preferred = skill in preferred_text if preferred_text else False

        # Check sentence context for the skill
        skill_context = ""
        skill_pos = jd_lower.find(skill)
        if skill_pos != -1:
            skill_context = jd_lower[max(0, skill_pos - 100):skill_pos + len(skill) + 100]

        has_required_language = any(word in skill_context for word in [
            'required', 'must', 'mandatory', 'essential', 'necessary', 'proficient'
        ])
        has_preferred_language = any(word in skill_context for word in [
            'preferred', 'nice to have', 'good to have', 'bonus', 'plus', 'optional'
        ])

        if skill_in_preferred or has_preferred_language:
            preferred_skills.append(skill)
        else:
            required_skills.append(skill)  # Default to required if unclear

    # If no distinction was made, treat all skills as required
    if not required_skills and not preferred_skills:
        required_skills = skills

    return {
        "required": required_skills,
        "preferred": preferred_skills
    }


def parse_job_description(jd_text: str) -> dict:
    """
    Main JD parsing function.
    Returns structured JD data.
    """
    skills = extract_skills_from_text(jd_text)
    skill_classification = classify_skills_by_priority(jd_text, skills)
    min_exp, max_exp = extract_experience_years_from_jd(jd_text)

    return {
        "job_title": extract_job_title(jd_text),
        "required_experience_text": extract_required_experience(jd_text),
        "min_experience_years": min_exp,
        "max_experience_years": max_exp,
        "all_skills": skills,
        "required_skills": skill_classification["required"],
        "preferred_skills": skill_classification["preferred"],
        "raw_text": jd_text,
    }
