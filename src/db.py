from __future__ import annotations
import json
import mysql.connector
from mysql.connector import MySQLConnection
from src.config import MYSQL

def get_conn() -> MySQLConnection:
    return mysql.connector.connect(**MYSQL)

def upsert_candidate(candidate_id: str, name=None, email=None, phone=None, location=None) -> None:
    con = get_conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO candidates(id, name, email, phone, location)
        VALUES (%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE
          name=VALUES(name), email=VALUES(email), phone=VALUES(phone), location=VALUES(location)
        """,
        (candidate_id, name, email, phone, location),
    )
    con.commit()
    cur.close()
    con.close()

def upsert_resume(candidate_id: str, source: str, raw_text: str, parsed: dict) -> None:
    con = get_conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO resumes(candidate_id, source, raw_text, parsed_json)
        VALUES (%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE
          source=VALUES(source), raw_text=VALUES(raw_text), parsed_json=VALUES(parsed_json)
        """,
        (candidate_id, source, raw_text, json.dumps(parsed)),
    )
    con.commit()
    cur.close()
    con.close()

def insert_job(job_id: str, title: str, jd_text: str, must_have: list[str], nice_to_have: list[str], min_exp_years: float, location: str | None):
    con = get_conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO jobs(id, title, jd_text, must_have, nice_to_have, min_exp_years, location)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        """,
        (job_id, title, jd_text, json.dumps(must_have), json.dumps(nice_to_have), min_exp_years, location),
    )
    con.commit()
    cur.close()
    con.close()

def get_job(job_id: str) -> dict:
    con = get_conn()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT * FROM jobs WHERE id=%s", (job_id,))
    row = cur.fetchone()
    cur.close()
    con.close()
    return row

def list_resume_candidate_ids() -> list[str]:
    con = get_conn()
    cur = con.cursor()
    cur.execute("SELECT candidate_id FROM resumes")
    rows = [r[0] for r in cur.fetchall()]
    cur.close()
    con.close()
    return rows

def get_resume_parsed(candidate_id: str) -> dict:
    con = get_conn()
    cur = con.cursor()
    cur.execute("SELECT parsed_json FROM resumes WHERE candidate_id=%s", (candidate_id,))
    row = cur.fetchone()
    cur.close()
    con.close()
    return json.loads(row[0]) if row and row[0] else {}

def upsert_features(candidate_id: str, job_id: str, f: dict) -> None:
    con = get_conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO features(candidate_id, job_id, sim_embedding, rule_musthave_hits, rule_musthave_total, years_exp, gap_penalty)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE
          sim_embedding=VALUES(sim_embedding),
          rule_musthave_hits=VALUES(rule_musthave_hits),
          rule_musthave_total=VALUES(rule_musthave_total),
          years_exp=VALUES(years_exp),
          gap_penalty=VALUES(gap_penalty)
        """,
        (
            candidate_id, job_id,
            f.get("sim_embedding"),
            f.get("rule_musthave_hits"),
            f.get("rule_musthave_total"),
            f.get("years_exp"),
            f.get("gap_penalty"),
        ),
    )
    con.commit()
    cur.close()
    con.close()

def upsert_ranking(candidate_id: str, job_id: str, score: float, reasons: dict) -> None:
    con = get_conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO rankings(job_id, candidate_id, score, reasons)
        VALUES (%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE
          score=VALUES(score),
          reasons=VALUES(reasons),
          created_at=CURRENT_TIMESTAMP
        """,
        (job_id, candidate_id, score, json.dumps(reasons)),
    )
    con.commit()
    cur.close()
    con.close()

def fetch_rankings(job_id: str) -> list[dict]:
    con = get_conn()
    cur = con.cursor(dictionary=True)
    cur.execute(
        "SELECT candidate_id, score, reasons, created_at FROM rankings WHERE job_id=%s ORDER BY score DESC",
        (job_id,),
    )
    rows = cur.fetchall()
    cur.close()
    con.close()
    # reasons is JSON string in some configs; ensure dict
    out = []
    for r in rows:
        rr = dict(r)
        if isinstance(rr.get("reasons"), str):
            rr["reasons"] = json.loads(rr["reasons"])
        out.append(rr)
    return out