"""
VayuEdge AI — Local Edge Server & SQLite Offline Clinical Triage Queue
Bharat Edge Builders 2027 (IIT Indore — IITI Drishti CPS)
Participant: Rhinkar Shah | Team: Itachi_rs
"""
import json
import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from edge_engine import VitalsInput, evaluate_edge_triage

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "clinic_edge.db"

app = FastAPI(title="VayuEdge AI (Offline Edge Triage)", version="1.0.0")


def _init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS triage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                risk_tier TEXT NOT NULL,
                news2_score INTEGER NOT NULL,
                anomaly_zscore REAL NOT NULL,
                inference_ms REAL NOT NULL,
                flags_json TEXT NOT NULL,
                recommended_action TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        conn.commit()


_init_db()


class VitalsPayload(BaseModel):
    patient_id: str
    age: int = 35
    heart_rate_bpm: float
    spo2_pct: float
    systolic_bp_mmhg: float
    resp_rate_rpm: float
    temp_c: float
    avpu: str = "A"


@app.get("/api/health")
def health():
    return {"status": "ok", "engine": "VayuEdge AI", "cloud_dependency": False, "team": "Itachi_rs"}


@app.post("/api/triage")
def run_triage(payload: VitalsPayload):
    res = evaluate_edge_triage(VitalsInput(**payload.model_dump()))
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO triage_log (patient_id, risk_tier, news2_score, anomaly_zscore, inference_ms, flags_json, recommended_action) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (res.patient_id, res.risk_tier, res.news2_score, res.anomaly_zscore, res.inference_ms, json.dumps(res.flags), res.recommended_action),
        )
        conn.commit()
    return res.to_dict()


@app.get("/api/queue")
def get_queue():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM triage_log ORDER BY CASE risk_tier WHEN 'RED' THEN 1 WHEN 'AMBER' THEN 2 ELSE 3 END, id DESC LIMIT 50"
        ).fetchall()
    return {"count": len(rows), "queue": [dict(r) for r in rows]}


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>VayuEdge AI — Offline Rural Clinic Triage</title>
<style>
  *{box-sizing:border-box;font-family:Inter,system-ui,sans-serif}
  body{margin:0;background:#071018;color:#e2e8f0;padding:24px}
  .hdr{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #1e293b;padding-bottom:14px;margin-bottom:20px}
  .grid{display:grid;grid-template-columns:380px 1fr;gap:20px}
  .card{background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:18px}
  input,select{width:100%;padding:9px;margin:4px 0 10px;border-radius:8px;border:1px solid #334155;background:#020617;color:#f8fafc}
  button{width:100%;padding:11px;border-radius:10px;border:none;background:#10b981;color:#022c22;font-weight:800;cursor:pointer}
  .RED{color:#f87171;font-weight:800}.AMBER{color:#fbbf24;font-weight:800}.GREEN{color:#34d399;font-weight:800}
  table{width:100%;border-collapse:collapse;font-size:13px} th,td{padding:8px;border-bottom:1px solid #1e293b;text-align:left}
</style></head><body>
<div class="hdr">
  <div><h2 style="margin:0;color:#34d399">VayuEdge AI — Offline Edge Clinical Triage</h2>
  <div style="font-size:12px;color:#94a3b8">Bharat Edge Builders 2027 (IIT Indore) · 100% Local CPU · Zero Cloud · Team Itachi_rs</div></div>
  <span style="background:#10b98122;color:#34d399;padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700">OFFLINE EDGE READY</span>
</div>
<div class="grid">
  <div class="card">
    <h3 style="margin-top:0">Patient Vitals</h3>
    <label>Patient ID</label><input id="pid" value="PHC-IND-104" />
    <label>Heart Rate (bpm)</label><input id="hr" type="number" value="124" />
    <label>SpO2 (%)</label><input id="spo2" type="number" value="89" />
    <label>Systolic BP (mmHg)</label><input id="sbp" type="number" value="92" />
    <label>Resp Rate (rpm)</label><input id="rr" type="number" value="26" />
    <label>Temp (C)</label><input id="temp" type="number" step="0.1" value="38.9" />
    <button onclick="triage()">Run Local Edge Triage (&lt;1ms)</button>
    <pre id="out" style="background:#020617;padding:10px;border-radius:8px;font-size:12px;overflow:auto;margin-top:12px"></pre>
  </div>
  <div class="card">
    <h3 style="margin-top:0">Priority-Sorted Local Clinic Queue (SQLite)</h3>
    <table><thead><tr><th>Patient</th><th>Tier</th><th>NEWS2</th><th>Z-Score</th><th>Latency</th><th>Action</th></tr></thead>
    <tbody id="qbody"></tbody></table>
  </div>
</div>
<script>
async function refresh(){
  const d = await (await fetch('/api/queue')).json();
  document.getElementById('qbody').innerHTML = d.queue.map(r =>
    `<tr><td>${r.patient_id}</td><td class="${r.risk_tier}">${r.risk_tier}</td><td>${r.news2_score}</td><td>${r.anomaly_zscore}</td><td>${r.inference_ms} ms</td><td>${r.recommended_action}</td></tr>`
  ).join('');
}
async function triage(){
  const body = {
    patient_id: document.getElementById('pid').value,
    heart_rate_bpm: +document.getElementById('hr').value,
    spo2_pct: +document.getElementById('spo2').value,
    systolic_bp_mmhg: +document.getElementById('sbp').value,
    resp_rate_rpm: +document.getElementById('rr').value,
    temp_c: +document.getElementById('temp').value
  };
  const r = await (await fetch('/api/triage',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
  document.getElementById('out').textContent = JSON.stringify(r, null, 2);
  refresh();
}
refresh();
</script></body></html>"""
