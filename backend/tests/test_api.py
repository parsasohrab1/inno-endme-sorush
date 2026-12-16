from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_health_is_synthetic_only():
    r=client.get("/api/health")
    assert r.status_code==200 and r.json()["data_mode"]=="synthetic_only"
    assert r.json()["clinical_use"] is False

def test_nine_modules():
    assert len(client.get("/api/modules").json())==9

def test_patient_labs():
    assert client.get("/api/patients/ENDO-001").status_code==200
    assert any(x["code"]=="HBA1C" for x in client.get("/api/patients/ENDO-001/labs").json())

def test_unknown_patient_404():
    assert client.get("/api/patients/NOT-REAL").status_code==404

def test_glucose_summary_is_descriptive():
    body=client.get("/api/patients/ENDO-001/glucose").json()
    assert body["summary"]["count"]==5
    assert "not a treatment target" in body["notice"]
