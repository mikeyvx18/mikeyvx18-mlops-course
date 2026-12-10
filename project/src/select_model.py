import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
REPORT_DIR = PROJECT_DIR / "artifacts" / "reports"

INPUT_FILE = REPORT_DIR / "recall_constrained_comparison.csv"
OUTPUT_FILE = REPORT_DIR / "model_selection.json"

MINIMUM_RECALL = 0.70

REQUIRED_COLUMNS = {
    "model",
    "threshold",
    "precision",
    "recall",
    "f1",
    "tp",
    "fp",
    "tn",
    "fn",
}


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Recall-constrained comparison not found: {INPUT_FILE}"
        )

    comparison = pd.read_csv(INPUT_FILE)

    if comparison.empty:
        raise ValueError(
            "Recall-constrained comparison file is empty."
        )

    missing_columns = REQUIRED_COLUMNS - set(comparison.columns)

    if missing_columns:
        raise ValueError(
            "Comparison file is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    if comparison["model"].isna().any():
        raise ValueError("Model names contain missing values.")

    if comparison["model"].duplicated().any():
        raise ValueError(
            "Comparison file contains duplicate model names."
        )

    numeric_columns = [
        "threshold",
        "precision",
        "recall",
        "f1",
        "tp",
        "fp",
        "tn",
        "fn",
    ]

    for column in numeric_columns:
        comparison[column] = pd.to_numeric(
            comparison[column],
            errors="coerce",
        )

        values = comparison[column].to_numpy(dtype=float)

        if not np.isfinite(values).all():
            raise ValueError(
                f"Column {column} contains missing or non-finite values."
            )

    # Validate threshold and metric ranges.
    if (
        (comparison["threshold"] < 0)
        | (comparison["threshold"] > 1)
    ).any():
        raise ValueError("Thresholds must be between 0 and 1.")

    for metric in ("precision", "recall", "f1"):
        if (
            (comparison[metric] < 0)
            | (comparison[metric] > 1)
        ).any():
            raise ValueError(
                f"{metric} values must be between 0 and 1."
            )

    # Confusion-matrix counts must be nonnegative integers.
    for column in ("tp", "fp", "tn", "fn"):
        if (
            (comparison[column] < 0)
            | (comparison[column] % 1 != 0)
        ).any():
            raise ValueError(
                f"{column} must contain nonnegative integer counts."
            )

        comparison[column] = comparison[column].astype(int)

    # Enforce the recall requirement independently.
    eligible = comparison[
        comparison["recall"] >= MINIMUM_RECALL - 1e-9
    ].copy()

    if eligible.empty:
        raise RuntimeError(
            "No model satisfies the minimum recall requirement "
            f"of {MINIMUM_RECALL:.2f}. No candidate can be selected."
        )

    # Explicitly maximize validation F1.
    # Precision and model name provide deterministic tie-breakers.
    eligible = eligible.sort_values(
        by=["f1", "precision", "model"],
        ascending=[False, False, True],
        kind="mergesort",
    ).reset_index(drop=True)

    candidate = eligible.iloc[0]

    selection = {
        "status": "preliminary_selection",
        "candidate_model": str(candidate["model"]),
        "selection_dataset": "validation",
        "selection_objective": (
            "maximize F1 subject to recall >= 0.70"
        ),
        "minimum_recall_requirement": MINIMUM_RECALL,
        "eligible_models": int(len(eligible)),
        "threshold": float(candidate["threshold"]),
        "precision": float(candidate["precision"]),
        "recall": float(candidate["recall"]),
        "f1": float(candidate["f1"]),
        "true_positives": int(candidate["tp"]),
        "false_positives": int(candidate["fp"]),
        "true_negatives": int(candidate["tn"]),
        "false_negatives": int(candidate["fn"]),
        "reason": [
            "Selected by highest validation F1 among models "
            "meeting the minimum recall requirement.",
            "Selection uses validation data only.",
            "The test dataset has not been used for model selection.",
        ],
        "test_data_used": False,
        "final_champion_confirmed": False,
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w") as file:
        json.dump(selection, file, indent=4)

    print("=" * 70)
    print("PRELIMINARY MODEL SELECTION")
    print("=" * 70)
    print(json.dumps(selection, indent=4))
    print(f"\nSaved: {OUTPUT_FILE}")
    print("\nPRELIMINARY MODEL SELECTION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
