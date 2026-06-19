 # AI-powered resume screening with **semantic analysis + structural matching**.  
 # Honest, strict scoring. Works for any Job Description. Built with FastAPI.

---
<img width="1527" height="727" alt="Screenshot 2026-06-19 153231" src="https://github.com/user-attachments/assets/8ce954a2-1763-4892-83e7-ec998a4825f5" />


## Features

- **Semantic Analysis** — `sentence-transformers` (MiniLM) for true contextual matching
- **Skill Gap Detection** — 500+ skills taxonomy across 20+ domains
- **Anti-Inflation Scoring** — Hard penalties for low semantic match, missing critical skills
- **Multi-format** — Accepts PDF, DOCX, TXT resumes (up to 20 at once)
- **Clean UI** — Dark glassmorphism frontend served by FastAPI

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
# Job Title: Business Development Executive (BDE)
Company
MDN Salesforce is a top-rated channel partner real estate company committed to helping clients
make informed and confident property decisions. We offer zero brokerage and 100% expert
guidance, ensuring complete transparency throughout the home-buying journey.
From understanding client budgets and lifestyle needs to shortlisting the right property,
managing documentation, and supporting clients until key handover, our experienced real
estate professionals guide customers at every step.
Whether you are a first-time homebuyer, investor, or end-user, MDN Salesforce ensures a
smooth, stress-free, and reliable experience — because your dream home deserves the right
guidance.
Job Role
We are looking for enthusiastic and target-oriented individuals for the role of Business
Development Executive (BDE) to handle lead generation, client coordination, and sales support
in the real estate industry.
Roles & Responsibilities
As a Business Development Executive, your key responsibilities will include:
∙ Generating leads through calls, references, social media, and other sources ∙
Understanding client requirements and suggesting suitable property options ∙
Coordinating and conducting client meetings and property site visits
∙ Explaining project details, pricing, offers, and investment opportunities to clients ∙
Maintaining regular follow-ups with prospective clients
∙ Converting leads into successful sales opportunities
∙ Achieving assigned sales targets and contributing to overall team goals
∙ Maintaining daily reports, client records, and activity updates
∙ Building and maintaining strong client relationships
Note: The above responsibilities are indicative in nature and may be modified or expanded
based on business requirements.
Qualifications
∙ Fresher’s / Final-Year Students / Recent Graduates can apply
∙ Bachelor’s degree in any stream preferred.
∙ Strong communication and interpersonal skills
Skills Required
∙ Strong communication, convincing, and client handling skills
∙ Basic understanding of sales, marketing, and MS Excel reporting
∙ Confident, self-motivated, and target-oriented mindset.
Salary
∙ Salary up to ₹3 – ₹6 LPA.
∙ Attractive incentives and performance bonuses
∙ High growth and earning opportunities for performers

# Resume 
<img width="615" height="647" alt="image" src="https://github.com/user-attachments/assets/f4bc6d57-06c8-45c5-b009-310c4e864f17" />


# Result
<img width="1528" height="768" alt="Screenshot 2026-06-19 154506" src="https://github.com/user-attachments/assets/38def098-06d8-4259-9aa1-29f1065250ba" />

<img width="1530" height="722" alt="Screenshot 2026-06-19 154354" src="https://github.com/user-attachments/assets/6c31b35e-48be-4d98-8b88-8e1dac4acfbd" />

---
## Example 2 outputs (Same resume on different JD)
<img width="1536" height="776" alt="Screenshot 2026-06-19 153006" src="https://github.com/user-attachments/assets/c42c4562-71c6-422b-a7a6-a5b8256e0777" />

<img width="1536" height="732" alt="Screenshot 2026-06-19 152947" src="https://github.com/user-attachments/assets/efe2e30f-e691-412e-95e1-e701849e5fd7" />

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
<img width="1532" height="785" alt="Screenshot 2026-06-19 152758" src="https://github.com/user-attachments/assets/32e925ef-86b4-43ec-b38f-97a4813d1ffd" />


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
