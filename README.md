<img width="1532" height="785" alt="Screenshot 2026-06-19 152758" src="https://github.com/user-attachments/assets/b7dc4782-3fd2-4cf3-9ae9-f332fbc9ed16" /># ResumeAI — Smart Resume Screening System

> AI-powered resume screening with **semantic analysis + structural matching**.  
> Honest, strict scoring. Works for any Job Description. Built with FastAPI.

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

# Resume  [BDE_Resume_Rahul_Sharma.pdf](https://github.com/user-attachments/files/29133614/BDE_Resume_Rahul_Sharma.pdf)
 
%PDF-1.4
%���� ReportLab Generated PDF document (opensource)
1 0 obj
<<
/F1 2 0 R /F2 3 0 R
>>
endobj
2 0 obj
<<
/BaseFont /Helvetica /Encoding /WinAnsiEncoding /Name /F1 /Subtype /Type1 /Type /Font
>>
endobj
3 0 obj
<<
/BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding /Name /F2 /Subtype /Type1 /Type /Font
>>
endobj
4 0 obj
<<
/Contents 8 0 R /MediaBox [ 0 0 595.2756 841.8898 ] /Parent 7 0 R /Resources <<
/Font 1 0 R /ProcSet [ /PDF /Text /ImageB /ImageC /ImageI ]
>> /Rotate 0 /Trans <<

>> 
  /Type /Page
>>
endobj
5 0 obj
<<
/PageMode /UseNone /Pages 7 0 R /Type /Catalog
>>
endobj
6 0 obj
<<
/Author (\(anonymous\)) /CreationDate (D:20260619095020+00'00') /Creator (\(unspecified\)) /Keywords () /ModDate (D:20260619095020+00'00') /Producer (ReportLab PDF Library - \(opensource\)) 
  /Subject (\(unspecified\)) /Title (\(anonymous\)) /Trapped /False
>>
endobj
7 0 obj
<<
/Count 1 /Kids [ 4 0 R ] /Type /Pages
>>
endobj
8 0 obj
<<
/Filter [ /ASCII85Decode /FlateDecode ] /Length 1295
>>
stream
Gatm:9lK&M&A@7.bb^$&ofA96h,@ge[n)Wte(BGaaG#o!&fZ^-8BSOKo&DeWD9#4a))Va'L*`#ShTWWXF:8b0@fN!b!0[RkIZ>RH@'PBpfBL-2#%idOVi,f+F#\b[0CFcgit7iTKubq2r.<56]5VkrUehB9,8Vh$>bJSkm_fFFM-uH3l^ej!J9etQaZdN"+'AF@+(+I[khkXr)F!DWKMMY3AJ4f44FHHuAkHPPDHU#A);JqlTden;IN6B^*Xr@&k]IP"ndO5llPRt8kIb>1FAc+V=WX@RT<?=F=uT\M@Wj>Q!o\WKl*)eN]_!c!Wra;n*fS-$kdO3;nUKb&ca+O8<d._!d29#3UF+N&an30,6o$lqs578cma9P$RZEm!/!M`e%@72,T5]KN<@(6FZYu5^QIb"F[focPND(9f9>GH\C5t&<i"?0u%!%T2R3h:gSZnh`P`5KF9(=F=;ScX8Q9NjSE5*!Pb[?T-^bC>:"7o#8"D0:KB"(7gA"&!N:bp.5FO]"e0isYG4IG!_JlPF1*H^?c?$MYN**6D-!<at&3EjmGXD<3j\c'pdc1T2H-J3e9lujH8?Q8,[j#5]&rqu?8+..fBhX;9TG-AD_p56I.gnH")1"MEL:)]9^>-r_P2DA&U170g_':$%8jp$(:hnPPYZE,?JIFup3Q[Y(h.AX>S(1B;$!<Kp=(!i:JRX!%JSLFpB`D`mt>$C]<\`>1t(:\_(YL3A*['SRr2"Bdhch4CRF8?;HP:=_@W-r%3DIknKA$ZZIr5p91;::)PKLE2HG9b<!50I$gqN58(35':d-3C<)GW=J.Nop/:AqDZrrGkq)1K\<jkJaU=D*Y:jPa*!D\MV,?;CAD"#V+'!Q\l:pjI5nlf9e$^@GMg%=\:D-_d;j?Ke(g1j&7813d'6#TP2#9oEMh,8@>6MH=UK%pq$N-hH&ifS4)6p9;EQ874m)GI-0PGUuoOGZ!*87mCSho-MrVbNV>;7<%mJXPB&<?pTb9=FtG-R8W*?(cbEk=Bd&a<3N!T);=-g%%3kY%WIJY,g)UZaW@3#E#o-anBGhaAKf9fBkZ.+-<EkI,oe3.5T^1]fcf]FN.IBIT!k2H%<eeImHNk1[<,#>]g@d/G/`X4#A4>^iZ)U2$)7/[JAhY26_)49dk!!qn7kL^p4kGj/Uhu_p,B@h5#uR88I'f*NF*6")5N&4ml-R>c#>tkB+pnZ;WK'-D^0+&tVe(68r@)JSFq[KpGiL-'r_[YnC\+22J%rOm51_Q"mL>#.b2GJJja)WKEC/^Ph4F_Xp_ON97UQ~>endstream
endobj
xref
0 9
0000000000 65535 f 
0000000061 00000 n 
0000000102 00000 n 
0000000209 00000 n 
0000000321 00000 n 
0000000524 00000 n 
0000000592 00000 n 
0000000872 00000 n 
0000000931 00000 n 
trailer
<<
/ID 
[<4ed79ab22e9243d3a1aad8e147815773><4ed79ab22e9243d3a1aad8e147815773>]
% ReportLab generated PDF document -- digest (opensource)

/Info 6 0 R
/Root 5 0 R
/Size 9
>>
startxref
2317
%%EOF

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
