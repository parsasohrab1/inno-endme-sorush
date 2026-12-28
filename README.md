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
python scripts/download_big_ideas_cgm.py
python scripts/evaluate_longitudinal_models.py
```

The UCI connector retrieves Thyroid Disease (ID 102) and Pima Indians Diabetes (ID 17). The CDC NHANES connector retrieves 2017-2018 public-use files for demographics, body measures, HbA1c, fasting glucose, sex-steroid hormones, diabetes questionnaire and triglycerides/LDL. The BIG IDEAs connector downloads the 16 small Dexcom CGM files (not the full 34 GB wearable archive) from PhysioNet v1.1.3, normalizes EGV records, and stores source/license/checksum metadata. It stores original XPT files, CSV exports, source URLs, row/column counts and SHA-256 checksums under `data/real/`.

NHANES is de-identified population survey data and is primarily cross-sectional; it is not an individual longitudinal EHR or CGM dataset. Use codebooks, sample eligibility, assay detection-limit codes, survey weights, strata and PSU as appropriate. The UCI thyroid benchmark is not a contemporary longitudinal thyroid lab panel. See [the full module coverage and limitations matrix](docs/DATA-COVERAGE-MATRIX.md).

### Module coverage summary

- **EndoLab AI:** synthetic longitudinal lab observations; public NHANES laboratory and UCI thyroid benchmarks.
- **GlycoAI:** real de-identified Dexcom G6 CGM from BIG IDEAs (16 high-normal/prediabetes participants, about 8-10 days each), plus NHANES HbA1c/fasting glucose and UCI Pima. This is a small prediabetes-risk research cohort, not a type 1/type 2 treatment cohort.
- **Thyroid AI:** UCI benchmark plus a governed import/evaluation lane for authorized longitudinal TSH/FT4/FT3 EHR extracts. No open patient-level longitudinal thyroid cohort is bundled; MIMIC-IV requires credentialing and a DUA.
- **Metabolic Twin / Obesity Intelligence:** synthetic repeated weight/BMI/waist/lipids and public NHANES population measures. Within-person forecasting requires authorized longitudinal clinical weight/lab exports.
- **HormoneTrack:** synthetic repeated hormone observations and NHANES surplus sex-steroid panel; longitudinal clinical hormone trajectories require an authorized EHR export.
- **Clinical Copilot:** synthetic workflow fixtures and public scientific documentation only; no patient-specific generated advice.
- **Patient 360:** synthetic longitudinal patient profiles; NHANES files joinable by SEQN within the same cycle (SEQN is not a clinical ID).
- **Doctor Analytics:** synthetic clinic-workflow events and public dataset metadata; no real clinic operations data.
- **Research Data:** provenance, manifests, checksums and data-quality research metadata for both lanes.

### CGM participant-held-out research benchmark

After the CGM download, install `scripts/requirements-cgm.txt` and run
`python scripts/evaluate_cgm_forecast.py` from the repository root.
It validates all 16 raw Dexcom file checksums and the demographics checksum
against the pinned [publisher list](docs/validation/big_ideas_cgm_sha256.txt),
excludes irregular and missing windows, and compares 30-minute-ahead forecasts
with persistence using leave-one-participant-out evaluation. See
[aggregate evidence](docs/validation/cgm_forecast_evidence.json).
The GlycoAI dashboard displays aggregate research metrics only, not a deployed
clinical predictor. External clinical workflow validation and physician review
remain necessary before TRL 5 can be demonstrated.

### 3. Longitudinal research evaluation and authorized clinical data

Run `python scripts/evaluate_longitudinal_models.py` after downloading BIG IDEAs and, where authorized, placing a de-identified longitudinal export at `data/real/authorized_clinical/longitudinal_measurements.csv`. The script uses chronological within-subject holdout and reports MAE/RMSE only when repeated observations are sufficient. It is a research linear-trend baseline, not clinical validation. Required schema, MIMIC-IV query example, governance and limitations are documented in [CLINICAL-DATA-ACCESS.md](docs/validation/CLINICAL-DATA-ACCESS.md).

### 4. Authorized clinical-site data (not included)

Real local patient records are not bundled or fabricated. A separate site-data lane requires a clinical partner, ethics/privacy approvals, data-use agreements, appropriate de-identification, security controls and a validation protocol.

## Safety and maturity

This is an engineering/research MVP, not a medical device cleared for clinical use. It does not diagnose, prescribe, calculate insulin doses, or replace clinicians. Synthetic and public research data do not establish clinical validity or TRL 5. TRL 5 remains a target requiring a prototype demonstration and documented validation in a relevant clinical environment, including authorized site data, clinician workflow evaluation, risk controls, security evidence and independent assessment.

## Structure
`frontend/` dashboard; `backend/` API and synthetic fixtures; `scripts/` reproducible synthetic generation and public-data acquisition; `docs/BRS/` business requirements; `docs/SRS/` software requirements; `docs/validation/` safety and TRL5 plan; `docs/DATA-COVERAGE-MATRIX.md` module-by-module data coverage.


## Endocrinologist-led validation and TRL 6 target

A structured expert-validation protocol is available at [ENDOCRINOLOGIST-VALIDATION-PROTOCOL.md](docs/validation/ENDOCRINOLOGIST-VALIDATION-PROTOCOL.md). It defines the endocrinologist's review tasks, a live relevant-workflow demonstration, privacy boundaries, eight acceptance criteria and a 10-working-day plan.

Generate the 30-case review pack (3 cases for each of the 10 modules):

```powershell
python scripts/generate_clinician_validation_pack.py
```

The generated JSON/CSV and SHA-256 manifest are placed under `docs/validation/test-cases/`. These are scenario templates, not real patient cases or clinical evidence. The physician records Pass / Pass with changes / Fail and findings; the engineering team resolves Critical/Major issues and reruns tests.

**Current status: TRL 6 target — validation in progress.** Do not claim TRL 6 demonstrated until the prototype has been run in a relevant endocrinology workflow and all TRL6-01…TRL6-08 evidence gates pass. A physician signature alone is not sufficient. Without longitudinal real TSH/FT4, weight/lab and hormone data, Thyroid AI, Metabolic Twin and HormoneTrack cannot claim validated individual prediction accuracy. No identifiable patient data may be sent to GitHub, email or chat.
