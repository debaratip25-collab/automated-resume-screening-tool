from __future__ import annotations
import re
from pathlib import Path
from rapidfuzz import process, fuzz

TOKEN_RE = re.compile(r"[a-zA-Z\+\#\.]{2,}")

def load_skills(skills_path: str) -> list[str]:
    skills = []
    for line in Path(skills_path).read_text(encoding="utf-8").splitlines():
        s = line.strip().lower()
        if s and not s.startswith("#"):
            skills.append(s)
    return sorted(set(skills))

def fuzzy_skills(text: str, skills: list[str], cutoff: int = 85) -> list[str]:
    tokens = set(TOKEN_RE.findall(text.lower()))
    hits = set()

    for t in tokens:
        m = process.extractOne(t, skills, scorer=fuzz.token_sort_ratio)
        if m and m[1] >= cutoff:
            hits.add(m[0])

    # Also catch multiword skills by substring check
    lower = text.lower()
    for s in skills:
        if " " in s and s in lower:
            hits.add(s)

    return sorted(hits)

def total_years(text: str) -> float | None:
    # looks for: 2 years, 3.5 yrs, 5+ years
    best = 0.0
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*\+?\s*(years|yrs|yr|y)\b", text.lower()):
        best = max(best, float(m.group(1)))
    return best if best > 0 else None

def detect_education(text: str) -> str | None:
    t = text.lower()
    if "b.tech" in t or "btech" in t:
        return "B.Tech"
    if "b.sc" in t or "bsc" in t:
        return "B.Sc"
    if "m.tech" in t or "mtech" in t:
        return "M.Tech"
    if "mba" in t:
        return "MBA"
    return None

def parse_resume(raw_text: str, skills: list[str]) -> dict:
    return {
        "skills": fuzzy_skills(raw_text, skills),
        "years_exp": total_years(raw_text),
        "education": detect_education(raw_text),
    }