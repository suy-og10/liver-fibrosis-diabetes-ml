"""Validate a normalized biopsy extract and build the fibrosis study cohort."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


PREDICTORS = [
    "age_years", "sex", "hba1c_percent", "bmi_kg_m2", "ast_u_l",
    "alt_u_l", "platelets_10e3_ul",
]
REQUIRED = ["participant_id", "diagnosed_diabetes", "fibrosis_stage", *PREDICTORS]


def build_cohort(frame):
    missing = sorted(set(REQUIRED) - set(frame.columns))
    if missing:
        raise ValueError(f"Missing input columns: {', '.join(missing)}")
    cohort = frame[REQUIRED].copy()
    ids = cohort["participant_id"].astype("string").str.strip()
    if ids.isna().any() or ids.eq("").any() or ids.duplicated().any():
        raise ValueError("Supply one index-biopsy row per unique, nonblank participant ID.")
    for column in ["diagnosed_diabetes", "fibrosis_stage", *PREDICTORS]:
        if column == "sex":
            continue
        values = pd.to_numeric(cohort[column], errors="raise")
        if np.isinf(values.to_numpy(dtype=float)).any():
            raise ValueError(f"{column} contains infinite values.")
        cohort[column] = values
    if not cohort["fibrosis_stage"].dropna().isin(range(5)).all():
        raise ValueError("Map biopsy fibrosis stages to integers 0 through 4 before import.")
    if not cohort["diagnosed_diabetes"].dropna().isin([0, 1]).all():
        raise ValueError("Map diagnosed diabetes to 0 or 1 before import.")

    eligible = (
        cohort["age_years"].ge(18)
        & cohort["fibrosis_stage"].notna()
        & cohort["diagnosed_diabetes"].notna()
    )
    cohort = cohort.loc[eligible].copy()
    if cohort.empty:
        raise ValueError("No adults with both a biopsy stage and known diabetes status.")
    cohort["participant_id"] = ids.loc[eligible]
    cohort["advanced_fibrosis"] = cohort["fibrosis_stage"].ge(3).astype("int8")
    return cohort


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", type=Path, help="Normalized, authorized biopsy extract in CSV format.")
    args = parser.parse_args()

    try:
        cohort = build_cohort(pd.read_csv(args.extract, dtype={"participant_id": "string"}))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Biopsy cohort build failed: {error}\n")

    output = Path("data/biopsy/processed")
    output.mkdir(parents=True, exist_ok=True)
    cohort.to_parquet(output / "cohort.parquet", index=False)
    counts = pd.crosstab(cohort["diagnosed_diabetes"], cohort["advanced_fibrosis"])
    print(counts.reindex(index=[0, 1], columns=[0, 1], fill_value=0).to_string())


if __name__ == "__main__":
    main()
