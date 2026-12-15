"""Build a participant-level cohort from the NHANES pre-pandemic release."""

import argparse
from pathlib import Path
from urllib.request import urlopen

import pandas as pd


DATA_URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles"
COMPONENTS = {
    "P_DEMO": ["RIDAGEYR", "RIAGENDR", "WTMECPRP", "SDMVSTRA", "SDMVPSU"],
    "P_LUX": ["LUAXSTAT", "LUXSMED"],
    "P_DIQ": ["DIQ010"],
    "P_GHB": ["LBXGH"],
    "P_BMX": ["BMXBMI", "BMXWAIST"],
    "P_BIOPRO": ["LBXSASSI", "LBXSATSI", "LBXSGTSI", "LBXSAL"],
    "P_CBC": ["LBXPLTSI"],
}


def load_component(directory, component, columns, download):
    path = directory / f"{component}.xpt"
    if not path.exists() and download:
        with urlopen(f"{DATA_URL}/{path.name}", timeout=30) as response:
            payload = response.read()
        if not payload.startswith(b"HEADER RECORD"):
            raise ValueError(f"CDC response for {component} was not a SAS transport file.")
        directory.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".part")
        temporary.write_bytes(payload)
        temporary.replace(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Supply the CDC file or use --download.")

    frame = pd.read_sas(path, format="xport", encoding=None)
    required = ["SEQN", *columns]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"{path.name} is missing expected columns: {', '.join(missing)}.")
    frame = frame[required]
    if frame["SEQN"].isna().any() or frame["SEQN"].duplicated().any():
        raise ValueError(f"{component} must have one row per participant with a valid SEQN.")
    return frame


def build_cohort(directory, download=False):
    cohort = load_component(directory, "P_DEMO", COMPONENTS["P_DEMO"], download)
    for component, columns in list(COMPONENTS.items())[1:]:
        measurements = load_component(directory, component, columns, download)
        cohort = cohort.merge(measurements, on="SEQN", how="left", validate="one_to_one")

    eligible = (
        cohort["RIDAGEYR"].ge(20)
        & cohort["LUAXSTAT"].eq(1)
        & cohort["LUXSMED"].notna()
        & cohort["DIQ010"].isin([1, 2])
    )
    cohort = cohort.loc[eligible].copy()
    cohort["diagnosed_diabetes"] = cohort["DIQ010"].eq(1).astype("int8")
    cohort["elevated_stiffness"] = cohort["LUXSMED"].ge(8.0).astype("int8")
    return cohort


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/cohort.parquet"))
    parser.add_argument("--download", action="store_true", help="Download missing CDC files.")
    args = parser.parse_args()

    try:
        cohort = build_cohort(args.raw_dir, args.download)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Cohort build failed: {error}\n")
    if cohort.empty:
        parser.exit(1, "Cohort build failed: no eligible participants.\n")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cohort.to_parquet(args.output, index=False)
    counts = pd.crosstab(cohort["diagnosed_diabetes"], cohort["elevated_stiffness"])
    counts = counts.reindex(index=[0, 1], columns=[0, 1], fill_value=0)
    print(counts.to_string())
    print(f"Saved {len(cohort):,} eligible participants to {args.output}")


if __name__ == "__main__":
    main()
