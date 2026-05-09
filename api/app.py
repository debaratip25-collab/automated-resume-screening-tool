from __future__ import annotations

import os
import uuid
import tempfile
import pandas as pd

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src import db
from src.ingest import read_text
from src.extract import load_skills, parse_resume
from src.rank import rank_job

app = FastAPI(title="Automated Resume Screening Tool (Advanced)", version="0.1.0")

# CORS for Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SKILLS_PATH = "data/skills_master_list.txt"


class JobIn(BaseModel):
    title: str
    jd_text: str
    must_have: list[str] = []
    nice_to_have: list[str] = []
    min_exp_years: float = 2.0
    location: str | None = None


@app.get("/")
def health():
    return {"ok": True, "service": "resume-screening"}


@app.post("/job/create")
def job_create(j: JobIn):
    job_id = str(uuid.uuid4())
    db.insert_job(
        job_id=job_id,
        title=j.title,
        jd_text=j.jd_text,
        must_have=j.must_have,
        nice_to_have=j.nice_to_have,
        min_exp_years=j.min_exp_years,
        location=j.location,
    )
    return {"job_id": job_id}


@app.post("/resume/upload")
async def resume_upload(
    candidate_id: str = Form(...),
    file: UploadFile = File(...),
):
    # ensure candidate exists
    db.upsert_candidate(candidate_id)

    suffix = os.path.splitext(file.filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    raw_text = read_text(tmp_path)
    os.unlink(tmp_path)

    skills = load_skills(SKILLS_PATH)
    parsed = parse_resume(raw_text, skills)

    db.upsert_resume(
        candidate_id=candidate_id,
        source=suffix.replace(".", "") or "unknown",
        raw_text=raw_text,
        parsed=parsed,
    )
    return {"ok": True, "candidate_id": candidate_id, "parsed": parsed}


@app.post("/rank/{job_id}")
def rank(job_id: str):
    results = rank_job(job_id)

    # export CSV for proof
    os.makedirs("outputs", exist_ok=True)
    rows = []
    for r in results:
        reasons = r["reasons"]
        rows.append(
            {
                "candidate_id": r["candidate_id"],
                "score": r["score"],
                "decision": reasons["decision"],
                "similarity": reasons["similarity"],
                "must_have_matched": reasons["must_have_matched"],
                "missing_must_haves": ", ".join(reasons["missing_must_haves"]),
                "years_exp": reasons["years_exp"],
            }
        )
    pd.DataFrame(rows).to_csv(f"outputs/ranking_{job_id}.csv", index=False)

    return results


@app.get("/rank/{job_id}")
def get_rank(job_id: str):
    return db.fetch_rankings(job_id)