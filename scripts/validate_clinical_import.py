"""Validate a de-identified, authorized longitudinal clinical import without exposing rows."""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/real/authorized_clinical/longitudinal_measurements.csv"
REQUIRED = {"subject_id", "observed_at", "analyte", "value", "unit", "source_system", "source_type", "is_synthetic"}
FORBIDDEN = {"name", "first_name", "last_name", "email", "phone", "mrn", "medical_record_number",
             "national_id", "ssn", "address", "date_of_birth", "dob"}


def main() -> int:
    if not SOURCE.exists():
        print("SKIP: no authorized clinical export supplied; no patient records were generated.")
        return 0
    with SOURCE.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = {x.strip().lower() for x in (reader.fieldnames or [])}
        missing = REQUIRED - fields
        forbidden = FORBIDDEN & fields
        if missing:
            print("ERROR: missing required columns: " + ", ".join(sorted(missing)))
            return 2
        if forbidden:
            print("ERROR: direct-identifier columns are forbidden: " + ", ".join(sorted(forbidden)))
            return 2
        rows = 0
        subjects = set()
        counts = Counter()
        for line, row in enumerate(reader, start=2):
            rows += 1
            if row.get("source_type") != "authorized_clinical_deidentified":
                print(f"ERROR: invalid source_type at line {line}")
                return 2
            if str(row.get("is_synthetic", "")).strip().lower() not in {"false", "0", "no"}:
                print(f"ERROR: is_synthetic must be false at line {line}")
                return 2
            if not row.get("subject_id") or not row.get("observed_at") or not row.get("analyte") or not row.get("unit"):
                print(f"ERROR: blank required value at line {line}")
                return 2
            try:
                float(row["value"])
            except (TypeError, ValueError):
                print(f"ERROR: non-numeric value at line {line}")
                return 2
            subjects.add(row["subject_id"])
            counts[row["subject_id"]] += 1
    repeated = sum(1 for n in counts.values() if n >= 2)
    print(f"VALID: {rows} de-identified rows; {len(subjects)} subjects; {repeated} subjects with repeated observations.")
    print("No patient-level values or identifiers were printed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
