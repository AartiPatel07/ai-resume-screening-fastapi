# ResumeAI — Smart Resume Screening System

> AI-powered resume screening with **semantic analysis + structural matching**.  
> Honest, strict scoring. Works for any Job Description. Built with FastAPI.

---

## Features

- 🧠 **Semantic Analysis** — `sentence-transformers` (MiniLM) for true contextual matching
- 🎯 **Skill Gap Detection** — 500+ skills taxonomy across 20+ domains
- ⚖️ **Anti-Inflation Scoring** — Hard penalties for low semantic match, missing critical skills
- 📄 **Multi-format** — Accepts PDF, DOCX, TXT resumes (up to 20 at once)
- 🏆 **Ranked Results** — Candidates sorted by score with full breakdown
- 🌐 **Clean UI** — Dark glassmorphism frontend served by FastAPI

---

## Scoring Weights

| Dimension          | Weight | Description |
|--------------------|--------|-------------|
| Semantic Similarity | 35%   | Embedding cosine similarity (JD vs Resume) |
| Skill Match         | 40%   | Weighted matched/missing skills ratio |
| Experience Match    | 15%   | Years detected vs JD requirement |
| Education Match     | 10%   | Degree level relevance |

**Anti-inflation rules:**
- Semantic score < 0.25 → overall score capped at 42
- Missing critical required skills → up to -25 point penalty
- Skill match ratio < 15% → additional penalty

---

## Setup

### 1. Clone / Navigate to project

```bash
cd "Smart Resume Screening System"
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Download spaCy language model

```bash
python -m spacy download en_core_web_sm
```

---

## Running the API

```bash
cd backend
python main.py
```

Server starts at: **http://localhost:8000**

- **UI:** http://localhost:8000/
- **API Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/api/health

---

## API Usage

### `POST /api/screen`

Screen resumes against a Job Description.

**Form Data:**
| Field | Type | Description |
|-------|------|-------------|
| `job_description` | string | Full JD text (min 50 chars) |
| `resumes` | file(s) | PDF, DOCX, or TXT files |

**Example with curl:**



---

## Approach Explanation

### 1. Resume Parsing
- **PDF** → `pdfplumber` (handles multi-column layouts)
- **DOCX** → `python-docx` (paragraphs + tables)
- **TXT** → multi-encoding fallback
- Extracts: candidate name (heuristic), experience years (regex + date ranges), education level

### 2. JD Parsing
- Extracts skills using multi-strategy: taxonomy matching (exact + phrase), section detection (`Skills:`, `Requirements:`)
- Classifies skills into **required** vs **preferred** based on contextual language
- Extracts experience requirement (range, min, or exact)

### 3. Matching Engine (Dual Layer)
- **Semantic layer:** `sentence-transformers/all-MiniLM-L6-v2` encodes JD + resume, computes cosine similarity
- **Structural layer:** Skill taxonomy matching, experience comparison, education check

### 4. Scoring (Anti-Inflation)
- Weighted formula across 4 dimensions
- 3 hard penalty rules to prevent inflated scores from keyword stuffing
- Grades: Excellent (≥80) / Good (≥65) / Average (≥50) / Weak (≥35) / Not Suitable (<35)

---

## Project Structure

```
Smart Resume Screening System/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── models.py            # Pydantic schemas
│   ├── skill_taxonomy.py    # 500+ skills database
│   ├── resume_parser.py     # PDF/DOCX/TXT parsing
│   ├── jd_parser.py         # JD requirement extraction
│   ├── matcher.py           # Semantic + TF-IDF engine
│   ├── scorer.py            # Scoring + explanation
│   └── requirements.txt
├── frontend/
│   ├── index.html           # UI
│   ├── style.css            # Dark glassmorphism design
│   └── app.js               # Frontend logic
└── README.md
```

---

## Notes

- First run downloads the `all-MiniLM-L6-v2` model (~90MB) — subsequent runs load from cache
- For best results, paste the **complete** JD including responsibilities and requirements
- Scanned/image PDFs will return low scores (no text can be extracted)
