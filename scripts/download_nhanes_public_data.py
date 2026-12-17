"""Download selected CDC NHANES public-use XPT files (2017-2018).

These are real, de-identified, cross-sectional population survey records.
They are NOT longitudinal patient records, not a CGM dataset, and not a
clinical validation cohort. Preserve CDC documentation, survey design,
weights, disclosure limitations, and source attribution.
Run: python scripts/download_nhanes_public_data.py
"""
from __future__ import annotations
from pathlib import Path
import hashlib, json
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "real" / "nhanes_2017_2018"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/"
FILES = {
    "DEMO_J": {"modules": ["Patient 360", "Doctor Analytics"], "purpose": "Demographics, age, sex, survey design and weights"},
    "BMX_J": {"modules": ["Metabolic Twin", "Obesity Intelligence", "EndoLab AI"], "purpose": "Weight, height, BMI, waist and body measurements"},
    "GHB_J": {"modules": ["GlycoAI", "EndoLab AI"], "purpose": "Glycohemoglobin (HbA1c)"},
    "GLU_J": {"modules": ["GlycoAI", "EndoLab AI"], "purpose": "Fasting plasma glucose"},
    "SSTST_J": {"modules": ["HormoneTrack", "EndoLab AI"], "purpose": "Surplus serum steroid hormone panel"},
    "DIQ_J": {"modules": ["GlycoAI", "Patient 360"], "purpose": "Self-reported diabetes questionnaire variables"},
    "TRIGLY_J": {"modules": ["Metabolic Twin", "EndoLab AI"], "purpose": "LDL/triglycerides laboratory data"}
}
manifest = []
session = requests.Session()
for code, meta in FILES.items():
    filename = f"{code}.xpt"
    url = BASE + filename
    response = session.get(url, timeout=120)
    response.raise_for_status()
    path = OUT / filename
    path.write_bytes(response.content)
    frame = pd.read_sas(path, format="xport", encoding="utf-8")
    csv_path = OUT / f"{code}.csv"
    frame.to_csv(csv_path, index=False)
    manifest.append({
        "dataset_id": f"CDC_NHANES_2017_2018_{code}",
        "source_type": "real_public_deidentified_survey",
        "source_organization": "US CDC / National Center for Health Statistics",
        "cycle": "2017-2018",
        "file_code": code,
        "file": str(csv_path.relative_to(ROOT / "data" / "real")).replace("\\", "/"),
        "raw_file": str(path.relative_to(ROOT / "data" / "real")).replace("\\", "/"),
        "rows": int(len(frame)), "columns": int(len(frame.columns)),
        "column_names": [str(c) for c in frame.columns],
        "sha256_xpt": hashlib.sha256(path.read_bytes()).hexdigest(),
        "source_url": url,
        "documentation_url": f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/{code}.htm",
        "modules": meta["modules"], "purpose": meta["purpose"],
        "limitations": [
            "Cross-sectional survey, not an individual longitudinal care record.",
            "Use NHANES survey weights, strata and PSU for population estimates where applicable.",
            "Missingness, subsample eligibility and laboratory detection-limit codes require codebook review.",
            "Do not use as a diagnostic or treatment dataset."
        ]
    })
    print(f"{code}: {len(frame)} rows x {len(frame.columns)} columns")
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(f"Manifest written: {OUT / 'manifest.json'}")
