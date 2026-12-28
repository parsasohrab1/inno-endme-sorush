from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import csv
import json
from . import data

ROOT = Path(__file__).resolve().parents[2]
REAL_DATA = ROOT / "data" / "real"
SYNTHETIC_DATA = ROOT / "data" / "synthetic"
CGM_DATA = REAL_DATA / "big_ideas_cgm"
CLINICAL_DATA = REAL_DATA / "authorized_clinical" / "longitudinal_measurements.csv"
MODEL_REPORT = REAL_DATA / "model_evaluation" / "evaluation_report.json"
CGM_FORECAST_EVIDENCE = ROOT / "docs" / "validation" / "cgm_forecast_evidence.json"
CLINICIAN_PACK = ROOT / "docs" / "validation" / "test-cases" / "manifest.json"
app = FastAPI(title="EndoMind 360 API", version="0.3.0", description="Clinician-supervised endocrine research dashboard; not for clinical use.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

MODULES = [
 {"id":"endolab","name":"EndoLab AI","description":"Longitudinal endocrine laboratory review; synthetic longitudinal fixtures and public NHANES/UCI research data","status":"demo+research"},
 {"id":"glyco","name":"GlycoAI","description":"Public real Dexcom G6 CGM research traces plus synthetic fixtures; cohort is small and prediabetes-focused","status":"real-public-research"},
 {"id":"thyroid","name":"Thyroid AI","description":"UCI benchmark plus governed longitudinal TSH/FT4 import; real clinical cohort requires approved access","status":"access-required"},
 {"id":"metabolic","name":"Metabolic Twin","description":"NHANES population measures and BIG IDEAs CGM context; longitudinal individual model requires authorized EHR data","status":"access-required"},
 {"id":"obesity","name":"Obesity Intelligence","description":"Synthetic weight/BMI/waist trends and public NHANES body measurements","status":"demo+research"},
 {"id":"hormone","name":"HormoneTrack","description":"NHANES sex-steroid panel plus governed longitudinal hormone EHR import lane","status":"access-required"},
 {"id":"copilot","name":"Clinical Copilot","description":"Synthetic workflow fixtures and curated public evidence references; no autonomous advice","status":"scaffold"},
 {"id":"patient360","name":"Patient 360","description":"Synthetic longitudinal patient profiles; public NHANES tables linkable within cycle by SEQN","status":"demo+research"},
 {"id":"analytics","name":"Doctor Analytics","description":"Synthetic workflow events and public dataset readiness metadata","status":"demo+research"},
 {"id":"datasets","name":"Research Data","description":"UCI, CDC NHANES and PhysioNet BIG IDEAs CGM data with provenance manifests and model evaluation","status":"real-data"}
]

def read_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default

def public_dataset_records():
    records = []
    for manifest_path in (REAL_DATA / "manifest.json", REAL_DATA / "nhanes_2017_2018" / "manifest.json"):
        records.extend(read_json(manifest_path, []))
    cgm_manifest = read_json(CGM_DATA / "manifest.json", {})
    if cgm_manifest:
        records.append({
            **cgm_manifest,
            "file": "big_ideas_cgm/cgm_readings.csv",
            "rows": cgm_manifest.get("readings", 0),
            "columns": 7,
            "modules": cgm_manifest.get("modules", ["GlycoAI"])
        })
    return records

@app.get("/api/health")
def health():
    return {"status":"ok","service":"endomind360-api","version":app.version,"data_mode":"synthetic_plus_public_research","clinical_use":False}

@app.get("/api/modules")
def modules():
    return MODULES

def get_patient(patient_id: str):
    patient=next((p for p in data.PATIENTS if p["id"]==patient_id),None)
    if not patient:
        raise HTTPException(status_code=404,detail="Patient not found in synthetic demo dataset")
    return patient

@app.get("/api/patients")
def patients():
    return data.PATIENTS

@app.get("/api/patients/{patient_id}")
def patient(patient_id: str):
    return get_patient(patient_id)

@app.get("/api/patients/{patient_id}/labs")
def labs(patient_id: str):
    get_patient(patient_id)
    return data.LABS.get(patient_id,[])

@app.get("/api/patients/{patient_id}/glucose")
def glucose(patient_id: str):
    get_patient(patient_id)
    readings=data.GLUCOSE.get(patient_id,[])
    values=[r["glucose_mg_dl"] for r in readings]
    summary={"count":len(values),"mean_mg_dl":round(sum(values)/len(values),1) if values else None,"min_mg_dl":min(values) if values else None,"max_mg_dl":max(values) if values else None}
    return {"readings":readings,"summary":summary,"notice":"Descriptive demo statistics only; not a treatment target or clinical recommendation."}

@app.get("/api/patients/{patient_id}/thyroid")
def thyroid(patient_id: str):
    get_patient(patient_id)
    return data.THYROID.get(patient_id,[])

@app.get("/api/patients/{patient_id}/metabolic")
def metabolic(patient_id: str):
    get_patient(patient_id)
    return data.METABOLIC.get(patient_id,[])

@app.get("/api/patients/{patient_id}/hormones")
def hormones(patient_id: str):
    get_patient(patient_id)
    return data.HORMONES.get(patient_id,[])

@app.get("/api/datasets")
def datasets():
    results=[]
    for item in public_dataset_records():
        path=REAL_DATA / item["file"]
        if not path.exists():
            continue
        with path.open(newline="",encoding="utf-8-sig") as f:
            reader=csv.DictReader(f)
            columns=reader.fieldnames or []
            preview=[]
            for row in reader:
                if len(preview)<5:
                    preview.append({k:v for k,v in row.items()})
        results.append({**item,"columns_preview":columns[:16],"preview":preview})
    return {"available":bool(results),"datasets":results,"data_type":"public_deidentified_research","clinical_use":False,"message":"Public research datasets include both cross-sectional population surveys and a small longitudinal CGM cohort; none is a connected local clinical-site record."}

@app.get("/api/data-sources")
def data_sources():
    synthetic=read_json(SYNTHETIC_DATA / "manifest.json", {})
    public=public_dataset_records()
    return {
        "synthetic": {
            "available": bool(synthetic),
            "manifest": synthetic,
            "notice": "Fictional engineering fixtures only; not clinical evidence."
        },
        "public_research": {
            "available": bool(public),
            "dataset_count": len(public),
            "datasets": [{"dataset_id":x.get("dataset_id",x.get("slug")),"name":x.get("name",x.get("file_code")),"modules":x.get("modules",[]),"rows":x.get("rows"),"source_url":x.get("source_url")} for x in public]
        },
        "real_cgm": {
            "available": (CGM_DATA / "cgm_readings.csv").exists(),
            "manifest": read_json(CGM_DATA / "manifest.json", {}),
            "notice": "Public de-identified research CGM; small high-normal/prediabetes cohort, not a clinical-site feed."
        },
        "authorized_clinical_site_data": {
            "available": CLINICAL_DATA.exists(),
            "file_present": CLINICAL_DATA.exists(),
            "notice": "Only approved de-identified partner/EHR exports. Never commit patient-level files to Git."
        },
        "clinical_use": False
    }

@app.get("/api/research/cgm")
def research_cgm():
    path = CGM_DATA / "cgm_readings.csv"
    manifest = read_json(CGM_DATA / "manifest.json", {})
    evidence = read_json(CGM_FORECAST_EVIDENCE, {})
    if not path.exists():
        return {"available": False, "manifest": manifest, "readings": [], "forecast_evidence": evidence, "clinical_use": False}
    readings = []
    participants = set()
    first_timestamp = None
    last_timestamp = None
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            total += 1
            participants.add(row.get("participant_id"))
            stamp = row.get("timestamp")
            first_timestamp = first_timestamp or stamp
            last_timestamp = stamp
            if len(readings) < 500:
                readings.append(row)
    return {
        "available": True, "dataset": manifest.get("name"),
        "source_url": manifest.get("source_url"), "license": manifest.get("license"),
        "participant_count": len(participants), "reading_count": total,
        "first_timestamp": first_timestamp, "last_timestamp": last_timestamp,
        "readings_preview": readings, "manifest": manifest,
        "forecast_evidence": evidence,
        "cohort_notice": "Small high-normal/prediabetes research cohort; not representative of diagnosed diabetes or clinical treatment.",
        "clinical_use": False
    }

@app.get("/api/model-evaluation")
def model_evaluation():
    report = read_json(MODEL_REPORT, {})
    if not report:
        return {"available": False, "status": "not_run", "clinical_use": False}
    return {"available": True, **report, "clinical_use": False}

@app.get("/api/validation/status")
def validation_status():
    pack = read_json(CLINICIAN_PACK, {})
    return {
        "trl_target": 6,
        "trl_status": "target_validation_in_progress",
        "protocol": "docs/validation/ENDOCRINOLOGIST-VALIDATION-PROTOCOL.md",
        "physician_review": "not_started",
        "scenario_pack_generated": bool(pack),
        "scenario_count": pack.get("case_count", 0),
        "modules_covered": pack.get("modules", 0),
        "acceptance_criteria": 8,
        "clinical_validation": False,
        "patient_data_required_for_current_review_sprint": False,
        "notice": "TRL 6 is not achieved until relevant-workflow demonstration and all evidence gates pass."
    }

@app.get("/api/analytics/overview")
def analytics():
    synthetic=read_json(SYNTHETIC_DATA / "manifest.json", {})
    records=public_dataset_records()
    evaluation = read_json(MODEL_REPORT, {})
    cgm = read_json(CGM_DATA / "manifest.json", {})
    return {"synthetic_patient_count":synthetic.get("patients",len(data.PATIENTS)),"module_count":len(MODULES),"public_dataset_count":len(records),"real_cgm_readings":cgm.get("readings",0),"authorized_clinical_data_available":CLINICAL_DATA.exists(),"model_evaluation_available":bool(evaluation),"data_mode":"synthetic_plus_public_research","clinical_outcomes_validated":False,"trl_target":6,"trl_status":"target_validation_in_progress"}
