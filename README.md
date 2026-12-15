# Liver Fibrosis Screening in Adults With Diabetes

This research project estimates elevated liver stiffness at the survey visit using routine clinical measurements. It uses public CDC NHANES 2017–March 2020 data. Elevated stiffness is a screening marker for fibrosis.

## Objectives

1. Compare elevated liver stiffness by diagnosed diabetes status in the eligible adult cohort.
2. Estimate adjusted associations between candidate predictors and elevated stiffness in adults with diagnosed diabetes.
3. Compare a regularized logistic regression model with FIB-4.
4. Explain predictor contributions using model coefficients and an individual prediction example.

## Study cohort

The cohort builder joins seven NHANES components by participant ID (SEQN). It includes adults aged 20 or older with a complete elastography exam, a recorded median liver stiffness value (LUXSMED), and a yes-or-no response for clinician-diagnosed diabetes. Elevated stiffness is defined as at least 8 kPa.

[CDC pre-pandemic elastography data and codebook](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/P_LUX.htm)

## Project status

Cohort preparation and the Objective 1 association analysis are complete. Predictor analysis, model development, interpretation, and the dashboard are pending. The current pipeline uses Python, pandas, NumPy, and PyArrow.

## Build the cohort

From the project root, run:

```powershell
python -m pip install -r requirements.txt
python build_cohort.py --download
```

If you already have the seven CDC transport files, place them in data/raw and run python build_cohort.py. The script saves data/processed/cohort.parquet and prints unweighted counts by diagnosed diabetes and elevated stiffness. In both dimensions, 0 means no and 1 means yes.

## Objective 1. Diabetes and elevated liver stiffness

After building the cohort, run:

```powershell
python analyze_association.py
```

The script writes weighted_prevalence.csv and adjusted_association.csv in
data/processed. It uses the NHANES examination weight (WTMECPRP), masked strata
(SDMVSTRA), and masked primary sampling units (SDMVPSU). The Taylor variance
calculation retains examined participants outside the analytic cohort with zero
influence. The prevalence intervals use a logit transformation and both outputs
use approximate normal 95% confidence intervals.

The regression compares diagnosed diabetes groups with adjustment for age
(linear per 10 years) and sex. The odds ratio describes a cross-sectional
association in the eligible cohort. The endpoint is elevated stiffness measured at the survey visit.

[CDC NHANES variance estimation tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx)

### Objective 1 results

The cohort contains 7,173 eligible adults. Participant and elevated-case counts
are unweighted. Prevalence and confidence intervals account for the survey design.

| Diagnosed diabetes | Participants | Elevated cases | Weighted prevalence (95% CI) |
|---|---:|---:|---:|
| No | 6,093 | 469 | 7.1% (6.1%-8.1%) |
| Yes | 1,080 | 258 | 25.8% (21.6%-30.5%) |

The age- and sex-adjusted odds ratio for elevated stiffness was **4.01**
(95% CI 3.22-4.99) for adults with diagnosed diabetes versus adults without
diagnosed diabetes.
