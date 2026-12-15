# Biopsy-confirmed advanced liver fibrosis in adults with diabetes

The revised study outcome is advanced fibrosis on liver biopsy (F3-F4 versus
F0-F2). The intended cohort is adults with fatty liver disease from the
[NIDDK NAFLD Adult Database 2](https://repository.niddk.nih.gov/study/88).
Patient-level access is pending. No biopsy-based results or trained model
are available yet.

## Prepare the biopsy cohort

Request the central histology review, baseline history, registration, physical
examination, and screening/follow-up laboratory tables. Once access is approved,
use the release codebook to link records by participant ID. Select one index
biopsy per adult, use diabetes status known by that date, and select clinical
predictor measurements at or before the biopsy within a documented window.
Map equivalent substages to the appropriate parent stage using the codebook.
Keep unknown biopsy stages and diabetes status missing.

Create an authorized local CSV with these columns:

```text
participant_id,diagnosed_diabetes,fibrosis_stage,age_years,sex,hba1c_percent,bmi_kg_m2,ast_u_l,alt_u_l,platelets_10e3_ul
```

Use 0/1 for diagnosed diabetes status and integers 0-4 for fibrosis stage.
Leave unavailable lab values blank. The import validates the normalized CSV;
it does not parse or join the NIDDK release tables.

```powershell
python build_biopsy_cohort.py data/biopsy/raw/index_biopsies.csv
```

This builds a local biopsy cohort. Confirm unique participant counts by diabetes
status and stage before fitting models. The new analysis will estimate
associations within the NIDDK clinical cohort. NHANES survey weights do not apply
to the NIDDK data. Keep restricted data and derived participant-level files in
institution-approved storage and outside Git.

## Study objectives

1. Compare biopsy-confirmed advanced fibrosis by diagnosed diabetes status within the fatty liver disease cohort.
2. Estimate adjusted predictor associations among adults with diagnosed diabetes.
3. Evaluate a model for biopsy-confirmed advanced fibrosis against FIB-4 on matched held-out participants.
4. Explain the model's overall and individual predictions.

Install the current cohort-builder dependencies with `python -m pip install -r requirements.txt`.
The analyses and model depend on approved participant-level data and release-specific mapping.
