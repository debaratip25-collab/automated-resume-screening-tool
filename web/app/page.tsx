"use client";

import { useMemo, useState } from "react";

type JobCreateResponse = { job_id: string };

type RankRow = {
  candidate_id: string;
  score: number;
  reasons: {
    similarity: number;
    must_have_matched: string;
    missing_must_haves: string[];
    years_exp: number;
    min_required_years: number;
    decision: "shortlist" | "reject";
  };
};

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function Home() {
  const [jobId, setJobId] = useState<string>("");
  const [status, setStatus] = useState<string>("");
  const [rows, setRows] = useState<RankRow[]>([]);

  const demoJob = useMemo(
    () => ({
      title: "Data Analyst (Demo)",
      jd_text:
        "We need a Data Analyst with strong SQL, Excel, and Power BI skills. 2+ years experience preferred. Familiarity with Python and pandas is a plus.",
      must_have: ["sql", "excel", "power bi"],
      nice_to_have: ["python", "pandas"],
      min_exp_years: 2.0,
      location: "Remote",
    }),
    []
  );

  async function createDemoJob() {
    setStatus("Creating job...");
    setRows([]);
    try {
      const res = await fetch(`${API_BASE}/job/create`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(demoJob),
      });
      if (!res.ok) throw new Error(`job/create failed: ${res.status}`);
      const data = (await res.json()) as JobCreateResponse;
      setJobId(data.job_id);
      setStatus(`Job created: ${data.job_id}`);
    } catch (e: any) {
      setStatus(e?.message || "Error creating job");
    }
  }

  async function uploadResume(candidateId: string, file: File) {
    const fd = new FormData();
    fd.append("candidate_id", candidateId);
    fd.append("file", file);

    const res = await fetch(`${API_BASE}/resume/upload`, {
      method: "POST",
      body: fd,
    });
    if (!res.ok) throw new Error(`resume/upload failed: ${res.status}`);
    return res.json();
  }

  async function onPickFiles(ev: React.ChangeEvent<HTMLInputElement>) {
    const files = ev.target.files ? Array.from(ev.target.files) : [];
    if (files.length === 0) return;

    setStatus(`Uploading ${files.length} resume(s)...`);
    try {
      for (const f of files) {
        const base = f.name.replace(/\.[^/.]+$/, "");
        const candidateId = base.toLowerCase().replace(/[^a-z0-9_]+/g, "_");
        await uploadResume(candidateId, f);
      }
      setStatus(`Uploaded ${files.length} resume(s).`);
    } catch (e: any) {
      setStatus(e?.message || "Error uploading resumes");
    } finally {
      ev.target.value = "";
    }
  }

  async function rank() {
    if (!jobId) {
      setStatus("Create a job first.");
      return;
    }
    setStatus("Ranking candidates...");
    try {
      const res = await fetch(`${API_BASE}/rank/${jobId}`, { method: "POST" });
      if (!res.ok) throw new Error(`rank failed: ${res.status}`);
      const data = (await res.json()) as RankRow[];
      setRows(data);
      setStatus(
        `Done. Ranked ${data.length} candidates. CSV saved in backend outputs/.`
      );
    } catch (e: any) {
      setStatus(e?.message || "Error ranking");
    }
  }

  return (
    <main
      style={{
        maxWidth: 980,
        margin: "0 auto",
        padding: 24,
        fontFamily: "system-ui",
      }}
    >
      <h1 style={{ fontSize: 24, fontWeight: 700 }}>
        Automated Resume Screening (Minimal Dashboard)
      </h1>

      <div style={{ marginTop: 12, display: "flex", gap: 8, flexWrap: "wrap" }}>
        <button
          onClick={createDemoJob}
          style={{
            padding: "10px 12px",
            borderRadius: 8,
            border: "1px solid #ccc",
            cursor: "pointer",
          }}
        >
          Create Demo Job
        </button>

        <label
          style={{
            padding: "10px 12px",
            borderRadius: 8,
            border: "1px solid #ccc",
            cursor: "pointer",
          }}
        >
          Upload Resumes (PDF/DOCX/TXT)
          <input
            type="file"
            multiple
            onChange={onPickFiles}
            style={{ display: "none" }}
          />
        </label>

        <button
          onClick={rank}
          disabled={!jobId}
          style={{
            padding: "10px 12px",
            borderRadius: 8,
            border: "1px solid #ccc",
            cursor: jobId ? "pointer" : "not-allowed",
            opacity: jobId ? 1 : 0.6,
          }}
        >
          Rank Candidates
        </button>
      </div>

      <p style={{ marginTop: 10, color: "#333" }}>
        <b>API:</b> {API_BASE} <br />
        <b>Job ID:</b> {jobId || "(not created yet)"} <br />
        <b>Status:</b> {status || "(idle)"}
      </p>

      <hr style={{ margin: "16px 0" }} />

      {rows.length > 0 ? (
        <div style={{ overflowX: "auto" }}>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
            <thead>
              <tr>
                <th style={th}>Candidate</th>
                <th style={th}>Score</th>
                <th style={th}>Decision</th>
                <th style={th}>Must-Have</th>
                <th style={th}>Missing</th>
                <th style={th}>Similarity</th>
                <th style={th}>Years</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.candidate_id}>
                  <td style={td}>{r.candidate_id}</td>
                  <td style={td}>{r.score.toFixed(4)}</td>
                  <td style={td}>{r.reasons.decision}</td>
                  <td style={td}>{r.reasons.must_have_matched}</td>
                  <td style={td}>
                    {(r.reasons.missing_must_haves || []).join(", ") || "-"}
                  </td>
                  <td style={td}>{Number(r.reasons.similarity).toFixed(4)}</td>
                  <td style={td}>{r.reasons.years_exp}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p style={{ color: "#666" }}>
          No rankings yet. Create job → upload resumes → rank.
        </p>
      )}
    </main>
  );
}

const th: React.CSSProperties = {
  textAlign: "left",
  padding: 10,
  borderBottom: "1px solid #ddd",
  whiteSpace: "nowrap",
};

const td: React.CSSProperties = {
  padding: 10,
  borderBottom: "1px solid #eee",
  verticalAlign: "top",
  whiteSpace: "nowrap",
};