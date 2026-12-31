"""
VayuEdge AI — 100% Offline Local Edge AI Clinical Triage & Vital-Sign Anomaly Engine
Built for Bharat Edge Builders 2027 (IIT Indore — IITI Drishti CPS, Healthcare Track)
Participant: Rhinkar Shah | Team: Itachi_rs
"""
import math
import time
from dataclasses import dataclass, asdict
from typing import List


@dataclass
class VitalsInput:
    patient_id: str
    age: int
    heart_rate_bpm: float
    spo2_pct: float
    systolic_bp_mmhg: float
    resp_rate_rpm: float
    temp_c: float
    avpu: str = "A"  # A=Alert, V=Voice, P=Pain, U=Unresponsive


@dataclass
class TriageResult:
    patient_id: str
    risk_tier: str            # RED (Emergency) | AMBER (Urgent) | GREEN (Routine)
    news2_score: int
    anomaly_zscore: float
    confidence: float
    flags: List[str]
    recommended_action: str
    inference_ms: float
    mode: str = "100%_OFFLINE_LOCAL_EDGE"

    def to_dict(self) -> dict:
        return asdict(self)


# Population baseline means & stds for lightweight on-device anomaly scoring (zero cloud dependency)
_BASELINES = {
    "hr": (76.0, 12.0),
    "spo2": (98.0, 1.3),
    "sbp": (118.0, 14.0),
    "rr": (16.0, 3.0),
    "temp": (36.8, 0.45),
}


def _news2_components(v: VitalsInput) -> tuple[int, List[str]]:
    score = 0
    flags: List[str] = []

    # Respiration rate
    if v.resp_rate_rpm <= 8 or v.resp_rate_rpm >= 25:
        score += 3
        flags.append(f"Critical respiration rate ({v.resp_rate_rpm} rpm)")
    elif v.resp_rate_rpm >= 21:
        score += 2
        flags.append(f"Elevated respiration rate ({v.resp_rate_rpm} rpm)")
    elif v.resp_rate_rpm <= 11:
        score += 1

    # SpO2
    if v.spo2_pct <= 91:
        score += 3
        flags.append(f"Severe hypoxia (SpO2 {v.spo2_pct}%)")
    elif v.spo2_pct <= 93:
        score += 2
        flags.append(f"Moderate hypoxia (SpO2 {v.spo2_pct}%)")
    elif v.spo2_pct <= 95:
        score += 1

    # Systolic BP
    if v.systolic_bp_mmhg <= 90 or v.systolic_bp_mmhg >= 220:
        score += 3
        flags.append(f"Critical blood pressure ({v.systolic_bp_mmhg} mmHg)")
    elif v.systolic_bp_mmhg <= 100:
        score += 2
        flags.append(f"Hypotension warning ({v.systolic_bp_mmhg} mmHg)")
    elif v.systolic_bp_mmhg <= 110:
        score += 1

    # Heart Rate
    if v.heart_rate_bpm <= 40 or v.heart_rate_bpm >= 131:
        score += 3
        flags.append(f"Critical heart rate ({v.heart_rate_bpm} bpm)")
    elif v.heart_rate_bpm >= 111:
        score += 2
        flags.append(f"Tachycardia ({v.heart_rate_bpm} bpm)")
    elif v.heart_rate_bpm <= 50 or v.heart_rate_bpm >= 91:
        score += 1

    # Temperature
    if v.temp_c <= 35.0:
        score += 3
        flags.append(f"Hypothermia ({v.temp_c} C)")
    elif v.temp_c >= 39.1:
        score += 2
        flags.append(f"High fever ({v.temp_c} C)")
    elif v.temp_c <= 36.0 or v.temp_c >= 38.1:
        score += 1

    # Consciousness (AVPU)
    if (v.avpu or "A").upper() != "A":
        score += 3
        flags.append(f"Altered consciousness (AVPU={v.avpu.upper()})")

    return score, flags


def evaluate_edge_triage(v: VitalsInput) -> TriageResult:
    """Runs deterministic NEWS2 + multi-vital Z-score anomaly fusion locally in <1ms."""
    t0 = time.perf_counter()
    news2, flags = _news2_components(v)

    zs = [
        abs(v.heart_rate_bpm - _BASELINES["hr"][0]) / _BASELINES["hr"][1],
        max(0.0, (_BASELINES["spo2"][0] - v.spo2_pct) / _BASELINES["spo2"][1]),
        abs(v.systolic_bp_mmhg - _BASELINES["sbp"][0]) / _BASELINES["sbp"][1],
        abs(v.resp_rate_rpm - _BASELINES["rr"][0]) / _BASELINES["rr"][1],
        abs(v.temp_c - _BASELINES["temp"][0]) / _BASELINES["temp"][1],
    ]
    rms_z = math.sqrt(sum(z * z for z in zs) / len(zs))

    if news2 >= 7 or any("Critical" in f or "Severe hypoxia" in f or "Altered consciousness" in f for f in flags) or rms_z >= 3.2:
        tier = "RED"
        action = "Immediate emergency physician intervention, oxygen support, and continuous bedside monitoring."
    elif news2 >= 4 or rms_z >= 1.9:
        tier = "AMBER"
        action = "Urgent nurse/clinician assessment within 15 minutes; repeat vitals and prepare referral."
    else:
        tier = "GREEN"
        action = "Routine PHC queue; standard vitals recheck in 4 hours."

    conf = min(0.99, round(0.86 + 0.02 * min(news2, 6), 3))
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    return TriageResult(
        patient_id=v.patient_id,
        risk_tier=tier,
        news2_score=news2,
        anomaly_zscore=round(rms_z, 2),
        confidence=conf,
        flags=flags or ["All vital signs within normal baseline"],
        recommended_action=action,
        inference_ms=elapsed_ms,
    )
