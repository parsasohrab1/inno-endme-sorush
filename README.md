# EndoMind 360

Integrated, clinician-supervised endocrinology and metabolic research dashboard. Ten modules: EndoLab AI, GlycoAI, Thyroid AI, Metabolic Twin, Obesity Intelligence, HormoneTrack, Clinical Copilot, Patient 360, Doctor Analytics and Research Data.

## Stack
React + TypeScript + Vite frontend; FastAPI backend; reproducible synthetic cohort; public research-data connectors; Pytest and GitHub Actions. SQLite/PostgreSQL persistence and production identity integrations remain planned extensions.

## Run locally
Backend: `cd backend && python -m venv .venv && pip install -r requirements.txt && uvicorn app.main:app --reload`
Frontend: `cd frontend && npm install && npm run dev`
API docs: http://127.0.0.1:8000/docs

## Synthetic and real data

The product maintains separate data lanes. Never mix them without an explicit source label.

### 1. Generate synthetic data for all ten modules

```powershell
python scripts/generate_synthetic_clinical_data.py --patients 250 --seed 360
```

Creates a deterministic fictional cohort, repeated endocrine/metabolic observations, CGM-like sample traces, and simulated module workflow events under `data/synthetic/`. These are engineering fixtures only; they are not real patients, clinically calibrated data, or evidence of model accuracy.

### 2. Download real public research data

```powershell
python scripts/download_public_datasets.py
python scripts/download_nhanes_public_data.py
```

The UCI connector retrieves Thyroid Disease (ID 102) and Pima Indians Diabetes (ID 17). The CDC NHANES connector retrieves 2017-2018 public-use files for demographics, body measures, HbA1c, fasting glucose, sex-steroid hormones, diabetes questionnaire and triglycerides/LDL. It stores original XPT files, CSV exports, source URLs, row/column counts and SHA-256 checksums under `data/real/`.

NHANES is de-identified population survey data and is primarily cross-sectional; it is not an individual longitudinal EHR or CGM dataset. Use codebooks, sample eligibility, assay detection-limit codes, survey weights, strata and PSU as appropriate. The UCI thyroid benchmark is not a contemporary longitudinal thyroid lab panel. See [the full module coverage and limitations matrix](docs/DATA-COVERAGE-MATRIX.md).

### Module coverage summary

- **EndoLab AI:** synthetic longitudinal lab observations; public NHANES laboratory and UCI thyroid benchmarks.
- **GlycoAI:** synthetic HbA1c/glucose/CGM-like traces; NHANES HbA1c and fasting glucose plus UCI Pima.
- **Thyroid AI:** synthetic repeated TSH/FT4/FT3; UCI Thyroid Disease benchmark, with dataset limitations.
- **Metabolic Twin / Obesity Intelligence:** synthetic repeated weight/BMI/waist/lipids; NHANES body measures and metabolic labs.
- **HormoneTrack:** synthetic repeated hormone observations; NHANES surplus sex-steroid panel.
- **Clinical Copilot:** synthetic workflow fixtures and public scientific documentation only; no patient-specific generated advice.
- **Patient 360:** synthetic longitudinal patient profiles; NHANES files joinable by SEQN within the same cycle (SEQN is not a clinical ID).
- **Doctor Analytics:** synthetic clinic-workflow events and public dataset metadata; no real clinic operations data.
- **Research Data:** provenance, manifests, checksums and data-quality research metadata for both lanes.

### 3. Authorized clinical-site data (not included)

Real local patient records are not bundled or fabricated. A separate site-data lane requires a clinical partner, ethics/privacy approvals, data-use agreements, appropriate de-identification, security controls and a validation protocol.

## Safety and maturity

This is an engineering/research MVP, not a medical device cleared for clinical use. It does not diagnose, prescribe, calculate insulin doses, or replace clinicians. Synthetic and public research data do not establish clinical validity or TRL 5. TRL 5 remains a target requiring a prototype demonstration and documented validation in a relevant clinical environment, including authorized site data, clinician workflow evaluation, risk controls, security evidence and independent assessment.

## Structure
`frontend/` dashboard; `backend/` API and synthetic fixtures; `scripts/` reproducible synthetic generation and public-data acquisition; `docs/BRS/` business requirements; `docs/SRS/` software requirements; `docs/validation/` safety and TRL5 plan; `docs/DATA-COVERAGE-MATRIX.md` module-by-module data coverage.
