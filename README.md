# AI Resume Screening System

A FastAPI service that ranks resumes against a job description. It combines sentence-embedding similarity with skill, experience and education scoring, and explains each result.

A personal project, built independently of employer work.

![Screening results in the web UI](https://github.com/user-attachments/assets/38def098-06d8-4259-9aa1-29f1065250ba)

## Features

- Screens up to 20 resumes (PDF, DOCX or TXT, 5 MB each) against one job description
- Semantic similarity with `sentence-transformers` (`all-MiniLM-L6-v2`), with a TF-IDF fallback if the model cannot load
- Skill matching against a taxonomy of 422 skills in 16 domains, with required skills weighted double
- Explicit penalties for irrelevant resumes and missing required skills
- Matched, missing and extra skills plus a short written explanation for every candidate
- Web UI and a REST API with interactive documentation

## Architecture

```mermaid
flowchart LR
    U[Web UI / API client] -->|job description + resumes| API[FastAPI /api/screen]
    API --> JD[JD parser]
    API --> RP[Resume parser]
    JD --> M[Matcher]
    RP --> M
    M --> S[Scorer and penalties]
    S --> R[Ranked results with explanations]
```

## How scoring works

| Dimension | Weight | Measures |
|---|---|---|
| Skill match | 40% | Share of job-description skills found, required skills counted twice |
| Semantic similarity | 35% | Cosine similarity of the two text embeddings |
| Experience | 15% | Years stated in the resume against the requirement |
| Education | 10% | Highest degree level detected |

Penalties applied to the weighted score:

| Condition | Effect |
|---|---|
| Semantic similarity below 0.25 | Score capped at 42 before other penalties |
| Required skills missing | Up to 25 points, in proportion to the share missing (ignored if 3 points or fewer) |
| Fewer than 15% of skills matched, with 5 or more in the job description | Up to 7.5 points |

Grades: Excellent (80+), Good (65+), Average (50+), Weak (35+), otherwise Not Suitable.

### Worked example

A sales resume screened against a business development role:

| Dimension | Score | Weighted |
|---|---|---|
| Skill match | 50.0 | 20.00 |
| Semantic similarity | 52.0 | 18.20 |
| Experience | 75.0 | 11.25 |
| Education | 100.0 | 10.00 |
| Weighted total | | 59.45 |
| One of three required skills missing | | -8.33 |
| **Final: Average Match** | | **51.1** |

![Score breakdown for one candidate](https://github.com/user-attachments/assets/6c31b35e-48be-4d98-8b88-8e1dac4acfbd)

## Quick start

Requires Python 3.11.

```bash
git clone https://github.com/AartiPatel07/Smart-Resume-Screening-System-AI-Powered-.git
cd Smart-Resume-Screening-System-AI-Powered-
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
python main.py
```

The embedding model is downloaded on first start. Then open:

- Web UI: http://localhost:8000/
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

### Docker

```bash
docker build -t resume-screener .
docker run --rm -p 8000:8000 resume-screener
```

## API

`POST /api/screen` takes multipart form data.

| Field | Type | Description |
|---|---|---|
| `job_description` | string | Full job description, at least 50 characters |
| `resumes` | files | One to 20 PDF, DOCX or TXT files |

```bash
curl -X POST http://localhost:8000/api/screen \
  -F "job_description=Job Title: Junior Python Developer
Required: Python, FastAPI, SQL and Docker
1+ years of experience
Bachelor's degree" \
  -F "resumes=@candidate_a.pdf" \
  -F "resumes=@candidate_b.docx"
```

The response holds the detected job title and key skills, a summary, and `results` sorted by `overall_score`. Each result includes the four dimension scores, `grade`, `matched_skills`, `missing_skills`, `extra_skills`, `explanation` and any `penalty_reason`.

![API documentation](https://github.com/user-attachments/assets/32e925ef-86b4-43ec-b38f-97a4813d1ffd)

## Project structure

```
backend/
  main.py             API routes and orchestration
  resume_parser.py    Text extraction, name, experience, education
  jd_parser.py        Title, skills and experience requirement
  matcher.py          Similarity and matching
  scorer.py           Weights, penalties, grades, explanations
  skill_taxonomy.py   Skills, aliases, education levels
  models.py           Request and response schemas
  tests/              Scoring tests
frontend/             HTML, CSS and JavaScript UI
```

## Tests

```bash
pip install pytest
cd backend
python -m pytest -q
```

The tests cover the scoring rules only, not parsing or the API.

## Limitations

- **Long documents are truncated.** The embedding model reads about the first 256 word pieces of each text, so later pages do not affect semantic similarity.
- **Experience is read only from explicit statements** such as "2 years of experience". Date ranges are not added up.
- **Skill matching can produce false positives.** Inside a skills section, "engineering" also matches the skill `gin`.
- **English and ASCII only.** Other characters are removed, which affects accented and non-Latin names.
- **One-word job titles** such as "Developer" are not extracted cleanly.
- **No OCR.** Scanned, image-only PDFs cannot be read.
- **No authentication.** Intended for local use.
- **Accuracy has not been evaluated** against human rankings.

## Roadmap

- [ ] Embed resumes in chunks and aggregate the similarities
- [ ] Match skills on word boundaries everywhere
- [ ] Calculate experience from date ranges
- [ ] Evaluate rankings against a hand-labelled set
- [ ] Add authentication and restrict CORS

## Responsible use

Scores are meant to help a person review applications. They should not be used to accept or reject candidates automatically.

## Author

**Aarti Patel**, AI/ML Engineer · [GitHub](https://github.com/AartiPatel07)
