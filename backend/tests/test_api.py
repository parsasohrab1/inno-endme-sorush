from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def test_health_reports_research_and_synthetic_sources():
    r=client.get("/api/health")
    assert r.status_code==200
    assert r.json()["data_mode"]=="synthetic_plus_public_research"
    assert r.json()["clinical_use"] is False

def test_ten_modules_including_research_data():
    modules=client.get("/api/modules").json()
    assert len(modules)==10
    assert any(m["id"]=="datasets" for m in modules)
    assert all(m.get("description") for m in modules)

def test_patient_labs():
    assert client.get("/api/patients/ENDO-001").status_code==200
    assert any(x["code"]=="HBA1C" for x in client.get("/api/patients/ENDO-001/labs").json())

def test_unknown_patient_404():
    assert client.get("/api/patients/NOT-REAL").status_code==404

def test_glucose_summary_is_descriptive():
    body=client.get("/api/patients/ENDO-001/glucose").json()
    assert body["summary"]["count"]==5
    assert "not a treatment target" in body["notice"]

def test_dataset_registry_is_safe_when_not_downloaded():
    body=client.get("/api/datasets").json()
    assert body["clinical_use"] is False
    assert "datasets" in body
    assert body["data_type"]=="public_deidentified_research"

def test_data_sources_separate_synthetic_public_and_site_data():
    body=client.get("/api/data-sources").json()
    assert body["clinical_use"] is False
    assert "synthetic" in body
    assert "public_research" in body
    assert body["authorized_clinical_site_data"]["available"] is False


def test_model_evaluation_endpoint_is_safe_before_data_download():
    body=client.get("/api/model-evaluation").json()
    assert body["clinical_use"] is False
    assert "available" in body

def test_data_sources_report_real_cgm_lane():
    body=client.get("/api/data-sources").json()
    assert "real_cgm" in body
    assert body["real_cgm"]["notice"]
    assert "authorized_clinical_site_data" in body


def test_public_cgm_endpoint_is_explicit_when_not_downloaded():
    body=client.get("/api/research/cgm").json()
    assert body["clinical_use"] is False
    assert "available" in body
    if body["available"]:
        assert body["reading_count"] >= len(body["readings_preview"])
        assert body["participant_count"] > 0


def test_validation_status_is_honest_before_physician_review():
    body=client.get("/api/validation/status").json()
    assert body["trl_target"] == 6
    assert body["trl_status"] == "target_validation_in_progress"
    assert body["physician_review"] == "not_started"
    assert body["clinical_validation"] is False
    assert body["patient_data_required_for_current_review_sprint"] is False


def test_cgm_forecast_evidence_is_research_only():
    body=client.get("/api/research/cgm").json()
    report=body["forecast_evidence"]
    assert report["status"] == "research_internal_participant_holdout"
    assert report["clinical_use"] is False
    assert report["trl5_demonstrated"] is False
    assert report["participants_evaluated"] == 16
    assert report["data"]["publisher_checksum_verified"] is True
