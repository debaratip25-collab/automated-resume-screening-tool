# Automated Resume Screening Tool (Advanced)

An ATS-style resume screening system that ingests resumes (PDF/DOCX/TXT), extracts skills & experience, compares them with a Job Description (JD), ranks candidates, flags missing must-have skills, and serves results via **FastAPI** + **MySQL** with a minimal **Next.js recruiter dashboard**.

> Built with synthetic/sample resumes for a course project (no real ATS data).

---

## Demo
- **Demo Video:** https://drive.google.com/file/d/1pugFv6PK3ysvUQAPqbTAn9WksVd_bIiW/view?usp=sharing
- Screenshots: see [`images/`](./images)

---

## Problem Statement
Recruiters receive many resumes per role. Manual screening is slow and inconsistent. This project simulates an Applicant Tracking System (ATS) pipeline to:
- standardize resume-to-JD matching
- rank candidates using semantic similarity + must-have rules
- provide explainable reasons (matched/missing skills, similarity score, experience check)

---

## Key Features
- Resume ingestion: **PDF / DOCX / TXT**
- Text cleaning + normalization
- Skill extraction (curated skill dictionary + **RapidFuzz** fuzzy matching)
- Experience estimation (regex-based years extraction)
- JD–resume semantic similarity using **Sentence-Transformers**
- Explainable scoring (must-have coverage + gap penalty + similarity)
- Candidate ranking + shortlist/reject decision
- Stores data in **MySQL** (audit-friendly tables)
- Generates CSV report: `outputs/ranking_<job_id>.csv`
- Minimal recruiter UI in **Next.js**

---

## Tech Stack
**Backend**
- Python 3.12.10
- FastAPI + Uvicorn
- MySQL (MySQL Workbench)
- sentence-transformers
- scikit-learn
- pandas, numpy
- rapidfuzz
- pdfminer.six, python-docx

**Frontend**
- Next.js (App Router) + React
- Fetch API to call FastAPI endpoints

---

## Project Architecture (High-level)
1. Upload resumes (PDF/DOCX/TXT)
2. Extract & clean text
3. Parse skills + estimate years of experience
4. Create features:
   - embedding similarity (JD vs resume summary)
   - must-have hits + missing must-haves
   - gap penalty
5. Score + rank + generate explanations
6. Store results in MySQL + export CSV
7. View results in Next.js dashboard

---

## Folder Structure
```
Automated-Resume-Screening-Tool/
├── api/                 # FastAPI app (endpoints)
├── src/                 # ingestion, parsing, features, ranking, db utils
├── data/                # JD + skill dictionary
├── resumes/             # synthetic resumes (sample)
├── outputs/             # generated CSV reports
├── images/              # screenshots for README/proof
├── docs/                # optional documentation
├── web/                 # Next.js dashboard
├── main.py              # run FastAPI server
├── requirements.txt
└── README.md
```

---

## Setup Instructions

### 1) Create MySQL database + tables
Open MySQL Workbench and run the schema SQL (provided in project docs/notes you created).
Ensure database name is:

- `resume_screening`

### 2) Backend (FastAPI)
From project root:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn api.app:app --reload --host 127.0.0.1 --port 8000
```

Open:
- Swagger UI: http://127.0.0.1:8000/docs

### 3) Frontend (Next.js)
In a new terminal:

```bash
cd web
npm install
```

Create `web/.env.local`:
```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

Run:
```bash
npm run dev
```

Open:
- Dashboard: http://localhost:3000

---

## How to Run a Demo (End-to-End)
1. Open Swagger: `http://127.0.0.1:8000/docs`
2. `POST /job/create` → copy `job_id`
3. `POST /resume/upload` → upload a few resumes from `resumes/`
4. `POST /rank/{job_id}` → returns ranked candidates + creates:
   - `outputs/ranking_<job_id>.csv`
5. Open the dashboard (Next.js) and run:
   - Create Demo Job → Upload Resumes → Rank Candidates

---

## Scoring Logic (Explainable)
Score combines:
- semantic similarity (embeddings)
- must-have coverage ratio
- experience ratio
- minus a gap penalty for missing must-haves

The API returns a `reasons` JSON including:
- similarity
- must-have matched (hits/total)
- missing must-haves
- years of experience
- shortlist/reject decision

---

## Sample Output
- CSV report saved to: `outputs/ranking_<job_id>.csv`
- Rankings stored in MySQL table: `rankings`

---

## Learning Outcomes
- NLP pipeline for unstructured document processing
- Skills extraction + fuzzy matching
- Embedding-based similarity scoring
- Explainable ranking & rule-based screening
- FastAPI service design + Swagger testing
- MySQL persistence for auditability
- Basic full-stack integration (Next.js + FastAPI)

---

## Disclaimer
This project uses synthetic/sample resumes and is intended for educational/demo purposes only.

## Author
Debarati