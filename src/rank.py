from __future__ import annotations
from src.features import build_features
from src.config import SHORTLIST_THRESHOLD
from src import db

def score_candidate(f: dict, min_req_years: float) -> float:
    sim = float(f["sim_embedding"])
    hits = int(f["rule_musthave_hits"])
    total = int(f["rule_musthave_total"])
    years = float(f["years_exp"])
    gap_penalty = float(f["gap_penalty"])

    must_ratio = hits / max(1, total)
    exp_ratio = min(1.0, (years / max(0.1, float(min_req_years))))

    score = 0.55 * sim + 0.35 * must_ratio + 0.10 * exp_ratio - gap_penalty
    return float(score)

def rank_job(job_id: str) -> list[dict]:
    job = db.get_job(job_id)
    must_have = job["must_have"]
    if isinstance(must_have, str):
        import json
        must_have = json.loads(must_have) if must_have else []
    jd_text = job["jd_text"]
    min_req = float(job["min_exp_years"] or 2.0)

    candidate_ids = db.list_resume_candidate_ids()

    results = []
    for cid in candidate_ids:
        parsed = db.get_resume_parsed(cid)
        f = build_features(jd_text, must_have, parsed)
        db.upsert_features(cid, job_id, f)

        score = score_candidate(f, min_req)
        decision = "shortlist" if score >= SHORTLIST_THRESHOLD and f["rule_musthave_hits"] == f["rule_musthave_total"] else "reject"

        reasons = {
            "similarity": round(f["sim_embedding"], 4),
            "must_have_matched": f"{f['rule_musthave_hits']}/{f['rule_musthave_total']}",
            "missing_must_haves": f["missing_must_haves"],
            "years_exp": f["years_exp"],
            "min_required_years": min_req,
            "decision": decision,
        }

        db.upsert_ranking(cid, job_id, score, reasons)
        results.append({"candidate_id": cid, "score": score, "reasons": reasons})

    results.sort(key=lambda x: x["score"], reverse=True)
    return results