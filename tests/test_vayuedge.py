from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_critical_hypoxia_red_tier():
    r = client.post(
        "/api/triage",
        json={
            "patient_id": "PHC-TEST-01",
            "age": 62,
            "heart_rate_bpm": 134,
            "spo2_pct": 88,
            "systolic_bp_mmhg": 86,
            "resp_rate_rpm": 27,
            "temp_c": 39.2,
            "avpu": "V",
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["risk_tier"] == "RED"
    assert body["news2_score"] >= 10
    assert body["inference_ms"] < 5.0
    assert body["mode"] == "100%_OFFLINE_LOCAL_EDGE"


def test_normal_patient_green_tier():
    r = client.post(
        "/api/triage",
        json={
            "patient_id": "PHC-TEST-02",
            "age": 28,
            "heart_rate_bpm": 74,
            "spo2_pct": 99,
            "systolic_bp_mmhg": 118,
            "resp_rate_rpm": 16,
            "temp_c": 36.8,
            "avpu": "A",
        },
    )
    assert r.status_code == 200
    assert r.json()["risk_tier"] == "GREEN"


def test_queue_persistence():
    r = client.get("/api/queue")
    assert r.status_code == 200
    assert r.json()["count"] >= 2
