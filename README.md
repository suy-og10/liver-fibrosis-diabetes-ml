# Liver Fibrosis Screening in Adults With Diabetes

This research project estimates elevated liver stiffness at the survey visit using routine clinical measurements. It uses public CDC NHANES 2017–March 2020 data. Elevated stiffness is a screening marker for fibrosis.

## Objectives

1. Compare elevated liver stiffness by diagnosed diabetes status in the eligible adult cohort.
2. Estimate adjusted associations between candidate predictors and elevated stiffness in adults with diagnosed diabetes.
3. Compare a regularized logistic regression model with FIB-4.
4. Explain predictor contributions using model coefficients and an individual prediction example.

## First milestone

Join P_DEMO, P_LUX, P_DIQ, P_GHB, P_BMX, P_BIOPRO, and P_CBC by SEQN. Select adults aged 20 or older with a complete elastography examination and a recorded median liver stiffness value. Define elevated stiffness as at least 8 kPa. Report the cohort counts by diabetes status and outcome before choosing the final predictors.

[CDC pre-pandemic elastography data and codebook](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/P_LUX.htm)

## Planned stack

Python, pandas, PyArrow, scikit-learn, Streamlit, and R survey.

Dataset preparation, model training, and the dashboard are pending.

## Build the cohort

From the project root, run:

```powershell
python -m pip install -r requirements.txt
python build_cohort.py --download
```

If you already have the seven CDC transport files, place them in data/raw and run python build_cohort.py. The script saves data/processed/cohort.parquet and prints unweighted counts by diagnosed diabetes and elevated stiffness. In both dimensions, 0 means no and 1 means yes.
