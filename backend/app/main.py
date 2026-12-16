from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import csv
import json
from . import data

ROOT = Path(__file__).resolve().parents[2]
REAL_DATA = ROOT / "data" / "real"
app = FastAPI(title="EndoMind 360 API", version="0.2.0", description="Clinician-supervised endocrine research dashboard; not for clinical use.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

MODULES = [
 {"id":"endolab","name":"EndoLab AI","description":"Longitudinal endocrine laboratory review","status":"demo"},
 {"id":"glyco","name":"GlycoAI","description":"Glucose and CGM trend analytics","status":"demo"},
 {"id":"thyroid","name":"Thyroid AI","description":"Structured thyroid follow-up","status":"research"},
 {"id":"metabolic","name":"Metabolic Twin","description":"Metabolic marker and body-measurement trends","status":"research"},
 {"id":"obesity","name":"Obesity Intelligence","description":"Weight and lifestyle follow-up","status":"demo"},
 {"id":"hormone","name":"HormoneTrack","description":"Hormone panel trends","status":"demo"},
 {"id":"copilot","name":"Clinical Copilot","description":"Curated clinical knowledge workspace scaffold","status":"planned"},
 {"id":"patient360","name":"Patient 360","description":"Unified longitudinal patient view","status":"demo"},
 {"id":"analytics","name":"Doctor Analytics","description":"Platform readiness and dataset indicators","status":"demo"},
 {"id":"datasets","name":"Research Data","description":"Public UCI thyroid and diabetes research datasets","status":"real-data"}
]

@app.get("/api/health")
def health():
    return {"status":"ok","service":"endomind360-api","version":app.version,"data_mode":"public_research_plus_synthetic_demo","clinical_use":False}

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
    manifest_path=REAL_DATA / "manifest.json"
    if not manifest_path.exists():
        return {"available":False,"datasets":[],"data_type":"public_deidentified_research","clinical_use":False,"message":"Public datasets not downloaded yet. Run: python scripts/download_public_datasets.py"}
    records=json.loads(manifest_path.read_text(encoding="utf-8"))
    results=[]
    for item in records:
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
    return {"available":bool(results),"datasets":results,"data_type":"public_deidentified_research","clinical_use":False,"message":"Research benchmarks only; not clinical records."}

@app.get("/api/analytics/overview")
def analytics():
    manifest=REAL_DATA / "manifest.json"
    count=len(json.loads(manifest.read_text(encoding="utf-8"))) if manifest.exists() else 0
    return {"synthetic_patient_count":len(data.PATIENTS),"module_count":len(MODULES),"public_dataset_count":count,"data_mode":"public_research_plus_synthetic_demo","clinical_outcomes_validated":False,"trl5_status":"in_progress_not_verified"}
