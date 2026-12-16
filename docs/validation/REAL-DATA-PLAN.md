# Public real-data integration and TRL 5 evidence plan

## Data sources integrated by downloader
- UCI Thyroid Disease (dataset 102; CC BY 4.0): thyroid benchmark for exploratory data profiling and model-pipeline engineering.
- UCI Pima Indians Diabetes (dataset 17): diabetes/metabolic benchmark. Retain UCI attribution and verify applicable terms before redistribution.

## Reproducible acquisition
1. Install backend requirements.
2. Run `python scripts/download_public_datasets.py`.
3. Verify `data/real/manifest.json` row/column counts and SHA-256 checksums.
4. Open Research Data in the dashboard. The API reports dataset availability and safe aggregate metadata; no raw individual-level row is shown by default.

## Dataset governance
- Public research datasets are not equivalent to consented local clinical data.
- Do not use the benchmarks to diagnose, triage, prescribe, calculate insulin doses, or make patient-specific recommendations.
- Validate missingness, duplicate rows, target leakage, class imbalance, label definitions, population shift, and subgroup performance.
- Keep train/validation/test partitions patient-independent where patient identifiers exist.
- Obtain institutional ethics, data-use, security, and clinical governance approvals before any prospective clinical-site data collection.

## TRL 5 exit criteria (not yet achieved)
- Benchmarked data ingestion with repeatable provenance and checksums.
- Versioned model pipeline, independent holdout evaluation, calibration, subgroup and external validation.
- Security/RBAC, audit trails, backup/restore, monitoring, and documented risk controls.
- Clinician-reviewed usability and workflow evaluation in a relevant simulated or controlled environment.
- Site-specific prospective pilot and signed acceptance evidence are still required. Downloading public datasets alone does not establish TRL 5.
