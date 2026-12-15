"""Estimate the association between diagnosed diabetes and elevated stiffness."""

from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from build_cohort import COMPONENTS, load_component


DESIGN_COLUMNS = ["SDMVSTRA", "SDMVPSU"]
Z95 = NormalDist().inv_cdf(0.975)


def design_covariance(design, influence):
    """Stratified, with-replacement Taylor variance of summed influences."""
    contributions = pd.DataFrame(influence, index=design.index)
    totals = contributions.groupby([design[name] for name in DESIGN_COLUMNS]).sum()
    covariance = np.zeros((influence.shape[1], influence.shape[1]))
    for _, stratum in totals.groupby(level=0):
        n_psu = len(stratum)
        if n_psu < 2:
            raise ValueError("Each survey stratum must contain at least two sampling units.")
        centered = stratum.to_numpy() - stratum.to_numpy().mean(axis=0)
        covariance += n_psu / (n_psu - 1) * (centered.T @ centered)
    return covariance


def weighted_prevalence(design):
    rows = []
    for diabetes in (0, 1):
        domain = design["diagnosed_diabetes"].eq(diabetes)
        weights = design.loc[domain, "WTMECPRP"].to_numpy()
        outcomes = design.loc[domain, "elevated_stiffness"].to_numpy()
        if not len(weights):
            raise ValueError(f"No observations for diabetes status {diabetes}.")
        prevalence = np.average(outcomes, weights=weights)
        if not 0 < prevalence < 1:
            raise ValueError("Logit confidence intervals require both outcome classes.")
        influence = np.zeros((len(design), 1))
        influence[domain, 0] = weights * (outcomes - prevalence) / weights.sum()
        se = np.sqrt(design_covariance(design, influence)[0, 0])
        logit = np.log(prevalence / (1 - prevalence))
        margin = Z95 * se / (prevalence * (1 - prevalence))
        lower, upper = 1 / (1 + np.exp(-np.array([logit - margin, logit + margin])))
        rows.append({
            "diagnosed_diabetes": diabetes,
            "participants": int(domain.sum()),
            "elevated_cases": int(outcomes.sum()),
            "weighted_prevalence": prevalence,
            "ci_lower": lower,
            "ci_upper": upper,
        })
    return pd.DataFrame(rows)


def adjusted_association(design):
    domain = design[["diagnosed_diabetes", "elevated_stiffness", "RIDAGEYR", "RIAGENDR"]].notna().all(axis=1)
    sample = design.loc[domain]
    age_decades = (sample["RIDAGEYR"] - 50) / 10
    x = np.column_stack([
        np.ones(len(sample)), sample["diagnosed_diabetes"],
        age_decades, sample["RIAGENDR"].eq(2),
    ])
    y = sample["elevated_stiffness"].to_numpy()
    weights = sample["WTMECPRP"].to_numpy()
    weights = weights / weights.mean()
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(x @ beta, -35, 35)))
        information = x.T @ ((weights * p * (1 - p))[:, None] * x)
        step = np.linalg.solve(information, x.T @ (weights * (y - p)))
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            break
    else:
        raise ValueError("Survey-weighted logistic regression did not converge.")

    p = 1 / (1 + np.exp(-np.clip(x @ beta, -35, 35)))
    information = x.T @ ((weights * p * (1 - p))[:, None] * x)
    score = (weights * (y - p))[:, None] * x
    influence = np.zeros((len(design), x.shape[1]))
    influence[domain] = np.linalg.solve(information, score.T).T
    se = np.sqrt(design_covariance(design, influence)[1, 1])
    odds_ratio, lower, upper = np.exp(beta[1] + np.array([0, -Z95, Z95]) * se)
    return pd.DataFrame([{
        "comparison": "Diagnosed diabetes vs no diagnosed diabetes",
        "adjustment": "Age and sex",
        "participants": len(sample),
        "odds_ratio": odds_ratio,
        "ci_lower": lower,
        "ci_upper": upper,
    }])


def main():
    output = Path("data/processed")
    cohort = pd.read_parquet(output / "cohort.parquet")
    demographics = load_component(Path("data/raw"), "P_DEMO", COMPONENTS["P_DEMO"], False)
    design = demographics.loc[demographics["WTMECPRP"].gt(0)].merge(
        cohort[["SEQN", "diagnosed_diabetes", "elevated_stiffness"]],
        on="SEQN", how="left", validate="one_to_one",
    )
    if design[DESIGN_COLUMNS].isna().any().any():
        raise ValueError("Positive-weight participants must have complete survey design identifiers.")
    prevalence = weighted_prevalence(design)
    association = adjusted_association(design)
    prevalence.to_csv(output / "weighted_prevalence.csv", index=False)
    association.to_csv(output / "adjusted_association.csv", index=False)
    print(prevalence.to_string(index=False))
    print(association.to_string(index=False))


if __name__ == "__main__":
    main()
