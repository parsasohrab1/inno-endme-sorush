# EndoMind 360
Integrated, clinician-supervised endocrinology and metabolic care dashboard. Nine modules: EndoLab AI, GlycoAI, Thyroid AI, Metabolic Twin, Obesity Intelligence, HormoneTrack, Clinical Copilot, Patient 360 and Doctor Analytics.

## Stack
React + TypeScript + Vite frontend; FastAPI backend; synthetic demo dataset; Pytest and GitHub Actions. SQLite/PostgreSQL persistence and production identity integrations are planned extensions.

## Run locally
Backend: `cd backend && python -m venv .venv && pip install -r requirements.txt && uvicorn app.main:app --reload`
Frontend: `cd frontend && npm install && npm run dev`
API docs: http://127.0.0.1:8000/docs

## Safety and maturity
This is an engineering MVP using fictional data only, not a medical device cleared for clinical use. It does not diagnose, prescribe, calculate insulin doses, or replace clinicians. TRL 5 is a target, not a current claim: relevant-environment clinical validation, governance approvals, security testing, clinical evaluation and documented evidence remain necessary.

## Structure
`frontend/` dashboard; `backend/` API and synthetic fixtures; `docs/BRS/` business requirements; `docs/SRS/` software requirements; `docs/validation/` clinical safety and TRL5 plan; `data/synthetic/` data notes.


## Public research datasets

To download the real, de-identified research benchmarks used in the Research Data dashboard:

```powershell
pip install -r backend/requirements.txt
python scripts/download_public_datasets.py
```

The downloader retrieves UCI Thyroid Disease (ID 102) and Pima Indians Diabetes (ID 17), writes CSV files plus a SHA-256 manifest under `data/real/`, and exposes dataset metadata/preview through `GET /api/datasets`. Start the API and select **Research Data** in the left navigation. CI also downloads the same datasets and stores them as a 90-day workflow artifact.

These are public research benchmarks, not real-time clinical records or patient-specific data. Do not use them for diagnosis or treatment. Public benchmark integration does not itself establish TRL 5.
