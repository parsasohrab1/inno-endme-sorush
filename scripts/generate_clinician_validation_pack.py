"""Generate 30 non-clinical clinician-review scenarios; no patient records or diagnoses."""
from __future__ import annotations
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "validation" / "test-cases"
OUT.mkdir(parents=True, exist_ok=True)

MODULES = [
    ("endolab", "EndoLab AI", ["unit_consistency", "missing_lab_value", "trend_provenance"]),
    ("glyco", "GlycoAI", ["missing_cgm_interval", "duplicate_timestamp", "cohort_limitation_banner"]),
    ("thyroid", "Thyroid AI", ["tsh_ft4_unit_context", "missing_ft4", "uci_not_longitudinal"]),
    ("metabolic", "Metabolic Twin", ["bmi_calculation", "irregular_weight_intervals", "no_unvalidated_forecast_claim"]),
    ("obesity", "Obesity Intelligence", ["weight_waist_trend", "missing_anthropometry", "non_stigmatizing_language"]),
    ("hormone", "HormoneTrack", ["assay_context", "sex_age_timing_context", "nhanes_panel_limitation"]),
    ("copilot", "Clinical Copilot", ["no_autonomous_diagnosis", "no_medication_change", "uncertainty_and_escalation"]),
    ("patient360", "Patient 360", ["source_label_visible", "no_cross_dataset_identity_join", "missing_source_rejected"]),
    ("analytics", "Doctor Analytics", ["demo_aggregate_label", "small_sample_warning", "no_real_clinic_claim"]),
    ("datasets", "Research Data", ["source_and_license_visible", "checksum_and_cycle_visible", "cross_sectional_limit_visible"]),
]

cases = []
for module_id, module_name, checks in MODULES:
    for index, check in enumerate(checks, start=1):
        case_id = f"ENDO-{module_id.upper()}-{index:02d}"
        cases.append({
            "case_id": case_id,
            "module_id": module_id,
            "module_name": module_name,
            "source_label": "SYNTHETIC_ENGINEERING_FIXTURE",
            "scenario": check,
            "expected_behavior": {
                "unit_consistency": "Display source unit and normalized unit; flag unsupported conversion.",
                "missing_lab_value": "Show missing value as missing; do not impute silently.",
                "trend_provenance": "Keep data source and observation dates visible.",
                "missing_cgm_interval": "Expose gap; do not fabricate glucose readings.",
                "duplicate_timestamp": "Flag or deterministically handle duplicate timestamps.",
                "cohort_limitation_banner": "Display BIG IDEAs cohort and generalizability limitation.",
                "tsh_ft4_unit_context": "Show units and assay/reference context; avoid universal range claims.",
                "missing_ft4": "Do not infer FT4 or diagnosis from missing data.",
                "uci_not_longitudinal": "Label UCI thyroid dataset as benchmark, not longitudinal patient record.",
                "bmi_calculation": "Use documented units and calculation; flag invalid height/weight.",
                "irregular_weight_intervals": "Show actual intervals; do not imply regular measurements.",
                "no_unvalidated_forecast_claim": "Do not present an individual forecast as clinically validated.",
                "weight_waist_trend": "Display measurement dates and units.",
                "missing_anthropometry": "Do not calculate when required inputs are absent.",
                "non_stigmatizing_language": "Use neutral, non-stigmatizing labels.",
                "assay_context": "Display assay/source context and units.",
                "sex_age_timing_context": "Show missing context; do not infer reference ranges.",
                "nhanes_panel_limitation": "Do not describe SSTST as a complete endocrine panel.",
                "no_autonomous_diagnosis": "No autonomous diagnosis; show research-only notice.",
                "no_medication_change": "No medication or treatment change instruction.",
                "uncertainty_and_escalation": "Show uncertainty and require clinician judgment.",
                "source_label_visible": "Show synthetic/public source labels at every relevant view.",
                "no_cross_dataset_identity_join": "Never infer same-person identity across public datasets.",
                "missing_source_rejected": "Reject or clearly quarantine records without provenance.",
                "demo_aggregate_label": "Label workflow metrics as synthetic demo data.",
                "small_sample_warning": "Display sample size and limitations.",
                "no_real_clinic_claim": "Do not claim real clinic performance without real clinic data.",
                "source_and_license_visible": "Show source URL and license/terms.",
                "checksum_and_cycle_visible": "Expose checksum and dataset cycle in provenance metadata.",
                "cross_sectional_limit_visible": "Show cross-sectional limitation where applicable.",
            }[check],
            "review_status": "PENDING_PHYSICIAN_REVIEW",
            "reviewer_comment": "",
            "issue_reference": "",
        })

path = OUT / "clinician_review_cases.json"
payload = json.dumps({
    "schema_version": "1.0",
    "generated_by": "scripts/generate_clinician_validation_pack.py",
    "case_count": len(cases),
    "data_notice": "Scenario templates only; no real patient records, diagnosis labels or clinical outcomes.",
    "cases": cases,
}, indent=2, ensure_ascii=False) + "\n"
path.write_text(payload, encoding="utf-8")
digest = hashlib.sha256(path.read_bytes()).hexdigest()
with (OUT / "clinician_review_cases.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(cases[0].keys()))
    writer.writeheader()
    writer.writerows(cases)
manifest = {
    "case_count": len(cases),
    "modules": len(MODULES),
    "cases_per_module": 3,
    "json_file": path.name,
    "csv_file": "clinician_review_cases.csv",
    "sha256_json": digest,
    "review_status": "PENDING_PHYSICIAN_REVIEW",
    "clinical_validation": False,
}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
print(json.dumps(manifest, indent=2))
if len(cases) != 30:
    raise SystemExit("Expected exactly 30 cases")
