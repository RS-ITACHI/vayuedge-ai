# VayuEdge AI — Bharat Edge Builders 2027 (IIT Indore — IITI Drishti CPS)

- **Participant**: Rhinkar Shah (`rhinkar.shah@iitgn.ac.in`, IIT Gandhinagar)
- **Team Name**: `Itachi_rs`
- **Track**: Healthcare Edge AI (₹5 Lakhs+ Prize Pool)
- **Deadline**: 04 Jan 2027
- **Local Project**: `D:\Antigravity\Hackathons\bharat-edge-builders-2027`

## Problem & Edge AI Solution
Rural Primary Health Centres (PHCs) in India face intermittent connectivity and acute doctor shortages. Cloud-dependent AI triage tools fail precisely when bandwidth drops.

**VayuEdge AI** runs **100% locally on standard CPU/edge hardware with zero cloud dependency**:
- **Sub-millisecond Local Inference (`< 1 ms`)**: Fuses clinical **NEWS2** early-warning scoring with multi-vital **RMS Z-score anomaly detection** across Heart Rate, SpO2, Systolic BP, Respiratory Rate, Temperature, and AVPU consciousness.
- **Actionable Risk Stratification**: Classifies patients into `RED` (Emergency), `AMBER` (Urgent 15-min review), and `GREEN` (Routine PHC queue) with plain-language clinical flags and recommended actions.
- **Offline SQLite Persistence (`clinic_edge.db`)**: Maintains a priority-sorted local waiting queue (`RED -> AMBER -> GREEN`) accessible on any clinic laptop/tablet via a lightweight FastAPI dashboard (`app.py`).

## Verification
- `python -m pytest -q` -> `3 passed` (verifies critical hypoxia `RED` triage, normal `GREEN` baseline, `< 5ms` inference latency, and SQLite queue persistence).

## Quick Run
```powershell
cd D:\Antigravity\Hackathons\bharat-edge-builders-2027
uvicorn app:app --reload --port 8020
```
