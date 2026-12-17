from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import csv
import json
from . import data

ROOT = Path(__file__).resolve().parents[2]
REAL_DATA = ROOT / "data" / "real"
SYNTHETIC_DATA = ROOT / "data" / "synthetic"
app = FastAPI(title="EndoMind 360 API", version="0.3.0", description="Clinician-supervised endocrine research dashboard; not for clinical use.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

MODULES = [
 {"id":"endolab","name":"EndoLab AI","description":"Longitudinal endocrine laboratory review; synthetic longitudinal fixtures and public NHANES/UCI research data","status":"demo+research"},
 {"id":"glyco","name":"GlycoAI","description":"HbA1c and glucose trends; synthetic CGM-like traces and public NHANES/UCI benchmarks","status":"demo+research"},
 {"id":"thyroid","name":"Thyroid AI","description":"Synthetic repeated TSH/FT4/FT3 and UCI thyroid research benchmark","status":"demo+research"},
 {"id":"metabolic","name":"Metabolic Twin","description":"Synthetic longitudinal metabolic markers and public NHANES population measures","status":"demo+research"},
 {"id":"obesity","name":"Obesity Intelligence","description":"Synthetic weight/BMI/waist trends and public NHANES body measurements","status":"demo+research"},
 {"id":"hormone","name":"HormoneTrack","description":"Synthetic hormone observations and public NHANES sex-steroid panel","status":"demo+research"},
 {"id":"copilot","name":"Clinical Copilot","description":"Synthetic workflow fixtures and curated public evidence references; no autonomous advice","status":"scaffold"},
 {"id":"patient360","name":"Patient 360","description":"Synthetic longitudinal patient profiles; public NHANES tables linkable within cycle by SEQN","status":"demo+research"},
 {"id":"analytics","name":"Doctor Analytics","description":"Synthetic workflow events and public dataset readiness metadata","status":"demo+research"},
 {"id":"datasets","name":"Research Data","description":"UCI and CDC NHANES public research datasets with provenance manifests","status":"real-data"}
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
    return {"available":bool(results),"datasets":results,"data_type":"public_deidentified_research","clinical_use":False,"message":"Research/population benchmarks only; not longitudinal clinical records."}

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
        "authorized_clinical_site_data": {
            "available": False,
            "notice": "Not connected. Requires partner authorization, governance approval and secure integration."
        },
        "clinical_use": False
    }

@app.get("/api/analytics/overview")
def analytics():
    synthetic=read_json(SYNTHETIC_DATA / "manifest.json", {})
    records=public_dataset_records()
    return {"synthetic_patient_count":synthetic.get("patients",len(data.PATIENTS)),"module_count":len(MODULES),"public_dataset_count":len(records),"data_mode":"synthetic_plus_public_research","clinical_outcomes_validated":False,"trl5_status":"in_progress_not_verified"}
