from __future__ import annotations
import json
from sentence_transformers import SentenceTransformer, util
from src.config import MODEL_NAME, GAP_PENALTY_PER_MISSING

_model = None

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def build_features(jd_text: str, must_have: list[str], parsed_resume: dict) -> dict:
    model = get_model()

    skills = parsed_resume.get("skills", []) or []
    edu = parsed_resume.get("education") or ""
    years = float(parsed_resume.get("years_exp") or 0.0)

    resume_summary = " ".join(skills) + " " + str(edu)

    sim = float(util.cos_sim(model.encode(jd_text), model.encode(resume_summary))[0][0])

    skills_set = {s.lower() for s in skills}
    must_norm = [s.lower() for s in (must_have or [])]
    hits = sum(1 for s in must_norm if s in skills_set)
    missing = [s for s in must_norm if s not in skills_set]

    gap_penalty = GAP_PENALTY_PER_MISSING * len(missing)

    return {
        "sim_embedding": sim,
        "rule_musthave_hits": hits,
        "rule_musthave_total": len(must_norm),
        "years_exp": years,
        "gap_penalty": gap_penalty,
        "missing_must_haves": missing,
    }