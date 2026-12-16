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
