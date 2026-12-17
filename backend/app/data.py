"""Fictional demo data only; never place identifiable health information here."""
PATIENTS = [
 {"id":"ENDO-001","display_name":"Demo Patient A","age_band":"40-49","care_tags":["Type 2 diabetes","Obesity follow-up"]},
 {"id":"ENDO-002","display_name":"Demo Patient B","age_band":"50-59","care_tags":["Thyroid follow-up"]},
 {"id":"ENDO-003","display_name":"Demo Patient C","age_band":"30-39","care_tags":["Hormone monitoring"]},
]
LABS = {
 "ENDO-001":[{"code":"HBA1C","display":"HbA1c","value":7.2,"unit":"%","observed_at":"2026-11-20","reference_low":4.0,"reference_high":5.6},{"code":"TSH","display":"TSH","value":2.1,"unit":"mIU/L","observed_at":"2026-11-20","reference_low":0.4,"reference_high":4.0},{"code":"LDL","display":"LDL-C","value":112,"unit":"mg/dL","observed_at":"2026-11-20","reference_low":0,"reference_high":100}],
 "ENDO-002":[{"code":"TSH","display":"TSH","value":5.4,"unit":"mIU/L","observed_at":"2026-11-18","reference_low":0.4,"reference_high":4.0},{"code":"FT4","display":"Free T4","value":1.0,"unit":"ng/dL","observed_at":"2026-11-18","reference_low":0.8,"reference_high":1.8}],
 "ENDO-003":[{"code":"PROLACTIN","display":"Prolactin","value":18,"unit":"ng/mL","observed_at":"2026-11-15","reference_low":5,"reference_high":25}]}
GLUCOSE={"ENDO-001":[{"timestamp":"2026-11-20T08:00:00Z","glucose_mg_dl":118},{"timestamp":"2026-11-20T12:00:00Z","glucose_mg_dl":154},{"timestamp":"2026-11-20T18:00:00Z","glucose_mg_dl":132},{"timestamp":"2026-11-21T08:00:00Z","glucose_mg_dl":109},{"timestamp":"2026-11-21T12:00:00Z","glucose_mg_dl":146}]}
THYROID={"ENDO-002":[{"observed_at":"2026-11-18","tsh_miu_l":5.4,"ft4_ng_dl":1.0,"report_summary":"Synthetic follow-up entry; correlate with history and original report."}]}
METABOLIC={"ENDO-001":[{"observed_at":"2026-11-20","weight_kg":91.0,"height_cm":170,"bmi":31.5},{"observed_at":"2026-08-20","weight_kg":93.0,"height_cm":170,"bmi":32.2}],"ENDO-002":[{"observed_at":"2026-11-18","weight_kg":82.0,"height_cm":178,"bmi":25.9}]}
HORMONES={"ENDO-003":[{"code":"PROLACTIN","display":"Prolactin","value":18,"unit":"ng/mL","observed_at":"2026-11-15"}]}
