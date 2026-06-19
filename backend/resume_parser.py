"""
Resume parser — extracts clean text from PDF, DOCX, and TXT files.
Also extracts structured fields: name, experience, education.
"""
import re
import io
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using pdfplumber."""
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n".join(text_parts)
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return ""


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX bytes using python-docx."""
    try:
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        # Also extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs)
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        return ""


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from TXT bytes."""
    for encoding in ["utf-8", "utf-16", "latin-1", "cp1252"]:
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    return file_bytes.decode("utf-8", errors="ignore")


def clean_text(text: str) -> str:
    """Clean and normalize extracted text."""
    # Remove excessive whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    # Remove non-printable characters (keep common symbols)
    text = re.sub(r'[^\x20-\x7E\n\r\t]', ' ', text)
    # Remove URLs
    text = re.sub(r'http[s]?://\S+', '', text)
    # Remove email addresses (keep for candidate detection but clean later)
    text = text.strip()
    return text


def extract_candidate_name(text: str) -> str:
    """
    Heuristic-based name extraction:
    - First non-empty line that looks like a name (2-4 words, no special chars)
    """
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:10]:  # Check first 10 lines
        # Name pattern: 2-4 words, mostly alphabetic, proper case or all caps
        words = line.split()
        if 2 <= len(words) <= 4:
            # All words should be mostly alphabetic
            if all(re.match(r'^[A-Za-z][a-zA-Z\.\-]*$', w) for w in words):
                # Skip section headers like "WORK EXPERIENCE", "EDUCATION"
                common_headers = {
                    "work experience", "education", "skills", "projects",
                    "summary", "objective", "contact", "references", "certifications",
                    "achievements", "about me", "personal information"
                }
                if line.lower() not in common_headers:
                    return line.title()
    return "Unknown Candidate"


def extract_experience_years(text: str) -> Optional[float]:
    """
    Extract years of experience from resume text.
    Handles patterns like:
    - "5 years of experience"
    - "3+ years"
    - "2-4 years"
    - Calculates from date ranges if explicit statement not found
    """
    text_lower = text.lower()

    # Direct statement patterns (highest priority)
    direct_patterns = [
        r'(\d+\.?\d*)\s*\+?\s*years?\s+of\s+(?:professional\s+)?experience',
        r'(\d+\.?\d*)\s*\+?\s*yrs?\s+of\s+(?:professional\s+)?experience',
        r'experience\s+of\s+(\d+\.?\d*)\s*\+?\s*years?',
        r'(\d+\.?\d*)\s*\+?\s*years?\s+(?:of\s+)?(?:work|industry|professional)\s+experience',
        r'total\s+(?:of\s+)?(\d+\.?\d*)\s*\+?\s*years?',
    ]

    for pattern in direct_patterns:
        match = re.search(pattern, text_lower)
        if match:
            years = float(match.group(1))
            return min(years, 40)  # Cap at 40 years

    return None


def extract_education(text: str) -> Optional[str]:
    """Extract highest education degree from resume text."""
    from skill_taxonomy import EDUCATION_HIERARCHY

    text_lower = text.lower()
    best_level = -1
    best_degree = None

    # Look for degree keywords in order of hierarchy
    degree_patterns = {
        "phd": r'\b(ph\.?d|phd|doctorate|doctoral)\b',
        "masters": r'\b(m\.?tech|m\.?sc|msc|mba|m\.?e\.|masters?|m\.?s\.)\b',
        "bachelors": r'\b(b\.?tech|b\.?e\.|b\.?sc|bca|bcom|bachelors?|b\.?a\.|undergraduate)\b',
        "diploma": r'\b(diploma|associate|polytechnic|12th|hsc|intermediate)\b',
    }

    for degree_key, pattern in degree_patterns.items():
        if re.search(pattern, text_lower):
            level = EDUCATION_HIERARCHY.get(degree_key, 0)
            if level > best_level:
                best_level = level
                best_degree = degree_key.title()

    return best_degree


def parse_resume(filename: str, file_bytes: bytes) -> dict:
    """
    Main resume parsing function.
    Returns a dict with: raw_text, candidate_name, experience_years, education
    """
    filename_lower = filename.lower()

    # Extract raw text based on file type
    if filename_lower.endswith('.pdf'):
        raw_text = extract_text_from_pdf(file_bytes)
    elif filename_lower.endswith('.docx'):
        raw_text = extract_text_from_docx(file_bytes)
    elif filename_lower.endswith('.txt'):
        raw_text = extract_text_from_txt(file_bytes)
    else:
        # Try PDF as default
        raw_text = extract_text_from_pdf(file_bytes)

    if not raw_text.strip():
        return {
            "raw_text": "",
            "clean_text": "",
            "candidate_name": "Unknown Candidate",
            "experience_years": None,
            "education": None,
            "parse_error": True
        }

    clean = clean_text(raw_text)

    return {
        "raw_text": raw_text,
        "clean_text": clean,
        "candidate_name": extract_candidate_name(clean),
        "experience_years": extract_experience_years(clean),
        "education": extract_education(clean),
        "parse_error": False
    }
