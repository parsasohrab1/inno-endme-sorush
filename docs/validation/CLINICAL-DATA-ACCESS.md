# Real Clinical Data Access and Import Protocol

## What is connected now

- BIG IDEAs Lab CGM v1.1.3 is a public, de-identified PhysioNet research dataset. The downloader retrieves only the 16 small Dexcom CGM CSV files and demographics, not the 34 GB wearable archive.
- NHANES is public population research data, but cross-sectional and not an individual longitudinal cohort.
- No patient-specific thyroid, metabolic or hormone EHR export is bundled in this repository.

## Why the remaining clinical data cannot be downloaded anonymously

Longitudinal TSH/FT4, weight and hormone measurements linked to the same person are protected clinical records. Public papers describe large cohorts, but do not grant redistribution rights to their row-level records. MIMIC-IV requires PhysioNet credentialing, human-subjects training and a signed data-use agreement. A hospital or clinic export requires its own ethics/privacy review, data-use agreement and approved de-identification.

## MIMIC-IV research route

After receiving approved MIMIC-IV access, run a query in the authorized MIMIC-IV environment. Confirm actual labels and units against the local `d_labitems` catalogue; do not assume one universal item ID.

Example query for a de-identified thyroid laboratory extract:

```sql
SELECT
  CAST(le.subject_id AS VARCHAR) AS subject_id,
  le.charttime AS observed_at,
  UPPER(dl.label) AS analyte,
  le.valuenum AS value,
  le.valueuom AS unit,
  'MIMIC-IV' AS source_system,
  'authorized_clinical_deidentified' AS source_type,
  FALSE AS is_synthetic
FROM mimiciv_hosp.labevents AS le
JOIN mimiciv_hosp.d_labitems AS dl
  ON le.itemid = dl.itemid
WHERE le.valuenum IS NOT NULL
  AND (
    LOWER(dl.label) LIKE '%thyroid stimulating hormone%'
    OR LOWER(dl.label) LIKE '%tsh%'
    OR LOWER(dl.label) LIKE '%free thyroxine%'
    OR LOWER(dl.label) LIKE '%free t4%'
    OR LOWER(dl.label) LIKE '%testosterone%'
    OR LOWER(dl.label) LIKE '%estradiol%'
    OR LOWER(dl.label) LIKE '%prolactin%'
    OR LOWER(dl.label) LIKE '%cortisol%'
    OR LOWER(dl.label) LIKE '%lh%'
    OR LOWER(dl.label) LIKE '%fsh%'
    OR LOWER(dl.label) LIKE '%shbg%'
  )
ORDER BY le.subject_id, le.charttime;
```

This query is a starting point, not a validated phenotype definition. Review label matches manually to prevent false positives (for example, short labels such as LH), inspect units, duplicate events, specimen type, assay changes and implausible values. MIMIC-IV is an ICU/hospital dataset and may not represent routine outpatient endocrine follow-up.

Weight and height may be recorded in chart events rather than laboratory events. Extract them separately using the MIMIC-IV `d_items` catalogue, with explicit item-label review and unit normalization. Do not mix charted and measured values without a provenance field.

## Required normalized import format

Place an approved, de-identified CSV at:

`data/real/authorized_clinical/longitudinal_measurements.csv`

Required columns:

| Column | Meaning |
|---|---|
| `subject_id` | Study-specific pseudonymous ID; never a direct identifier |
| `observed_at` | ISO 8601 observation timestamp |
| `analyte` | TSH, FT4, WEIGHT, BMI, TESTOSTERONE, etc. |
| `value` | Numeric observation |
| `unit` | Original or normalized unit, explicitly populated |
| `source_system` | Approved EHR / research system name |
| `source_type` | Must equal `authorized_clinical_deidentified` |
| `is_synthetic` | Must be false |

Keep source exports, linkage keys and any re-identification key outside this repository. Do not commit patient-level files to Git. The repository .gitignore must exclude `data/real/authorized_clinical/`.

## Model evaluation

Run:

```powershell
python scripts/evaluate_longitudinal_models.py
```

The report uses a chronological within-subject holdout and reports MAE/RMSE only when there are enough repeated measurements. It is a transparent linear-trend baseline, not a validated clinical model. GlycoAI uses public CGM; Thyroid AI, Metabolic Twin and HormoneTrack remain marked insufficient until an approved longitudinal clinical extract is supplied.

## Governance and validation gates

1. Confirm institutional authority, IRB/ethics determination and data-use agreement.
2. Remove direct identifiers at source; assess date-shift and quasi-identifier risk.
3. Preserve source, assay, unit, device, sampling, missingness and transformation metadata.
4. Store the clinical export outside version control; restrict access and encrypt at rest/in transit.
5. Freeze patient-level train/validation/test partitions; never split adjacent time points randomly across train and test.
6. Evaluate temporal and external-site performance, subgroup error, calibration, missingness sensitivity and drift.
7. Obtain clinician review and prospective silent-mode evaluation before any clinical workflow use.

## Source references

- BIG IDEAs PhysioNet v1.1.3: https://physionet.org/content/big-ideas-glycemic-wearable/1.1.3/
- MIMIC-IV access process: https://mimic.mit.edu/docs/faq/how-to-get-access.html
- NHANES documentation: https://wwwn.cdc.gov/nchs/nhanes/
- Thyroid Studies Collaboration: https://www.thyroid-studies.org/

No public or synthetic dataset by itself establishes clinical validity or TRL 5.
