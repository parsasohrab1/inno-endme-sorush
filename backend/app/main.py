from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import data

app = FastAPI(title="EndoMind 360 API", version="0.1.0", description="Synthetic-data clinician dashboard MVP; not for clinical use.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

MODULES = [
 {"id":"endolab","name":"EndoLab AI","description":"Longitudinal endocrine laboratory review","status":"demo"},
 {"id":"glyco","name":"GlycoAI","description":"Glucose and CGM trend analytics","status":"demo"},
 {"id":"thyroid","name":"Thyroid AI","description":"Structured thyroid follow-up","status":"demo"},
 {"id":"metabolic","name":"Metabolic Twin","description":"Metabolic marker and body-measurement trends","status":"demo"},
 {"id":"obesity","name":"Obesity Intelligence","description":"Weight and lifestyle follow-up","status":"demo"},
 {"id":"hormone","name":"HormoneTrack","description":"Hormone panel trends","status":"demo"},
 {"id":"copilot","name":"Clinical Copilot","description":"Curated clinical knowledge workspace scaffold","status":"planned"},
 {"id":"patient360","name":"Patient 360","description":"Unified longitudinal patient view","status":"demo"},
 {"id":"analytics","name":"Doctor Analytics","description":"Synthetic clinic-level operational metrics","status":"demo"}]

@app.get("/api/health")
def health():
    return {"status":"ok","service":"endomind360-api","version":app.version,"data_mode":"synthetic_only","clinical_use":False}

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

@app.get("/api/analytics/overview")
def analytics():
    return {"synthetic_patient_count":len(data.PATIENTS),"module_count":len(MODULES),"data_mode":"synthetic_only","clinical_outcomes_validated":False,"trl5_status":"not_yet_validated"}
