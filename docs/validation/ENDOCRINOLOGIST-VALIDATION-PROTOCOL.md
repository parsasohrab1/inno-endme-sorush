# EndoMind 360 — Endocrinologist Validation Protocol (TRL 6 Demonstrator)

Purpose: structured expert verification of the engineering prototype in an endocrinology workflow without importing identifiable patient records or claiming clinical validation.

Current constraint: no licensed longitudinal thyroid, metabolic or hormone cohort is available. The only integrated real longitudinal sensor stream is the public BIG IDEAs Dexcom CGM research cohort, a small cohort not representative of diagnosed diabetes treatment. NHANES is primarily cross-sectional. Synthetic cases are fictional engineering fixtures.

Important: a physician review is not a substitute for clinical outcome validation, a prospective clinical study, ethics approval or regulatory authorization. This protocol supports a TRL 6 engineering demonstrator claim only after the prototype is demonstrated in a relevant endocrinology workflow, all critical acceptance criteria pass and evidence is recorded. A review of screenshots or slides alone is insufficient.

## 1. Role and workload

Ask one practicing endocrinologist to act as clinical domain reviewer. The physician reviews synthetic test cases and public research-data views only. No patient records, identifiers, credentials or treatment decisions are requested. Estimated workload: 2–3 sessions of 60–90 minutes plus a short written review.

## 2. Tasks for the endocrinologist

### Task A — Clinical content and safety review (Session 1, 60–90 min)
1. Review intended use: research / decision-support prototype, not autonomous diagnosis or prescribing.
2. Review analyte dictionary and units for TSH, FT4, FT3, HbA1c, glucose, weight, BMI, prolactin and sex-steroid measurements.
3. Identify misleading labels, reference-range assumptions, missing age/sex/pregnancy/assay context and unsafe wording.
4. Review warning banner, uncertainty display, missing-data behavior and source labels (synthetic vs public research).
5. Classify each issue Critical / Major / Minor and provide rationale. Do not enter patient-identifiable information.

### Task B — Module-by-module review (Session 2, 60–90 min)
Review at least 3 prepared scenarios per module (normal / borderline / abnormal or missing-data edge case):
- EndoLab AI: unit consistency, trend presentation and abnormal-value flags.
- GlycoAI: CGM trace integrity, missing readings, time-in-range calculations if displayed, and explicit limitation that the public cohort is not a diabetes treatment cohort.
- Thyroid AI: TSH/FT4/FT3 unit and reference-range caveats; UCI labels are not longitudinal thyroid follow-up.
- Metabolic Twin: weight/BMI/waist calculation consistency and no unsupported individual forecast claims.
- Obesity Intelligence: anthropometric calculations, trend labels and non-stigmatizing language.
- HormoneTrack: assay, sex, age, timing and unit caveats; NHANES SSTST is not a complete endocrine profile.
- Clinical Copilot: no diagnosis, medication changes or patient-specific treatment instructions.
- Patient 360: every record shows source and synthetic/public status; no cross-dataset identity matching.
- Doctor Analytics: demo workflow statistics are not presented as real clinic performance.
- Research Data: source, license, cycle, limitations and provenance are visible.

Record Pass / Pass with changes / Fail and a short reason for each scenario. The physician must not be asked to validate statistical model accuracy from clinical intuition alone.

### Task C — Live workflow demonstration (Session 3, 60 min)
1. Run the application on the intended demonstration machine or approved test environment.
2. Ask the physician to open a case, inspect provenance, review a trend, inspect a warning, identify uncertainty and record feedback.
3. Observe usability without coaching; record completion, errors, confusing labels and time-on-task.
4. Demonstrate that no real patient data are required and no autonomous treatment action is available.
5. Record build/commit ID, environment, date, duration and test-case IDs.

### Task D — Final expert review

The physician signs the summary only if findings are accurately represented. Signature means domain review of this prototype and test cases; it does not certify clinical efficacy, diagnostic accuracy, routine-care safety or regulatory compliance.

## 3. Test-case pack

Engineering prepares at least 30 versioned test cases: 3 per module, using synthetic data and permitted public research data only. Each case records case ID, module, source label (SYNTHETIC or PUBLIC_RESEARCH), scenario, expected behavior, fixture version/checksum, actual output, pass/fail and issue reference.

Include missing values, unit mismatch, out-of-range values, duplicated timestamps, irregular intervals, implausible values, unknown analyte, conflicting reference ranges, stale data and source-provenance loss.

No case may contain a real name, MRN, address, phone, exact date of birth or other direct identifier.

## 4. TRL 6 engineering demonstrator acceptance criteria

| ID | Acceptance criterion | Evidence required |
|---|---|---|
| TRL6-01 | Prototype deployed and run in a relevant endocrinology review workflow | Environment record, build SHA, screenshots/logs without personal data |
| TRL6-02 | Ten modules demonstrated with at least 3 test cases each | Versioned test pack and execution results |
| TRL6-03 | Physician completes the scripted workflow | Observed task sheet, completion and time-on-task |
| TRL6-04 | No unresolved Critical safety/usability findings | Issue register and closure evidence |
| TRL6-05 | Synthetic/public provenance remains visible throughout | Automated tests and physician review |
| TRL6-06 | No unsupported diagnosis/treatment/prescription is emitted | Safety test results |
| TRL6-07 | Model evaluation is reproducible and dataset-specific | Script, configuration, metrics, split strategy and limitations |
| TRL6-08 | Known gaps and non-clinical intended use are disclosed | Signed review summary and release notes |

A failed critical criterion blocks the TRL 6 claim. A physician signature alone never satisfies these criteria.

## 5. Model-specific evaluation boundaries

- GlycoAI: evaluate public BIG IDEAs CGM using participant-separated and chronological holdout where feasible. Report sample size, participant count, horizon, missingness and MAE/RMSE. Do not generalize to all diabetes populations.
- Thyroid AI: without longitudinal real TSH/FT4/FT3 data, validate data handling, unit checks, reference-range context, UI and behavior on synthetic fixtures / UCI benchmark only. Do not claim patient-level longitudinal prediction accuracy.
- Metabolic Twin: without repeated real person-level weight/lab data, validate calculations, scenario mechanics, sensitivity and data-quality behavior only. No validated individual forecast claim.
- HormoneTrack: without repeated real clinical hormone measurements, validate assay/unit/context handling and missing-data behavior only. No validated individual hormone trajectory claim.
- Report model metrics only where a genuine eligible test set exists. Never manufacture metrics to fill a report.

## 6. Physician review form

| Field | Entry |
|---|---|
| Reviewer role | Endocrinologist |
| Reviewer name / credential | Optional in public repo; keep private contact details outside Git |
| Review date | YYYY-MM-DD |
| Product version / commit SHA | Exact build |
| Environment | Test workstation / approved clinical workflow demo |
| Modules reviewed | Module IDs |
| Test-case IDs | IDs only |
| Critical / Major / Minor findings | Count + issue references |
| Overall result | Pass / Pass with changes / Fail |
| Limitations acknowledged | Yes / No |
| Reviewer comments | No patient information |
| Signature / confirmation | Store signed copy outside public Git if it contains personal details |

## 7. Data and privacy rules

- Do not ask the physician to send patient records through email, GitHub, chat or this repository.
- Do not collect identifiable patient data for this validation sprint.
- If actual patient data are proposed, stop and require institutional approval, ethics/privacy review, data-use agreement, secure environment, minimization, de-identification and a separate protocol.
- Store only aggregate review results and non-identifying test-case references in this repository.
- Keep signed documents with personal contact details in an approved private location, not the public repository.

## 8. Suggested 10-working-day plan

| Day | Activity | Owner |
|---|---|---|
| 1–2 | Freeze build; prepare 30 test cases, scripts and reviewer pack | Product/engineering |
| 3 | Physician safety/content review | Endocrinologist |
| 4–5 | Resolve critical/major issues; commit fixes | Engineering |
| 6 | Module-by-module expert review | Endocrinologist |
| 7–8 | Fix issues and rerun regression tests | Engineering |
| 9 | Live workflow demonstration | Engineering + endocrinologist |
| 10 | Close evidence pack and decide TRL gate | Product lead + reviewer |

## 9. TRL status wording

Until every acceptance criterion is evidenced, use:

> TRL 6 target — validation in progress. EndoMind 360 has a functioning engineering prototype and public/synthetic research-data lanes. Expert review and relevant-workflow demonstration are planned/in progress. Clinical efficacy and patient-level prediction for Thyroid AI, Metabolic Twin and HormoneTrack are not established.

Only after all criteria pass may the release note say:

> TRL 6 engineering demonstrator demonstrated in a relevant endocrinology review workflow. This does not imply clinical validation, regulatory clearance or authorization for autonomous clinical decisions.