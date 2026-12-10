# Predicting 30-day customer repurchase

[Read the report](summary.pdf). This version reports development and validation only. September–November 2011 are reserved for testing.

## Reproduce the analysis

Use Python 3.12. From the repository root, run the following in PowerShell.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
    .\.venv\Scripts\python.exe run_validation.py --refresh
    .\.venv\Scripts\python.exe verify_validation.py
    .\.venv\Scripts\python.exe evaluate_fixed.py

On macOS or Linux, use python3 to create the environment and .venv/bin/python for subsequent commands. The analysis generates PDF figures directly. Poppler is optional for PNG previews. No account, pretrained weights or previous outputs are needed.

## Data

D. Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original archive is included unchanged at data/online-retail.zip. The loader checks its SHA-256 and retains only development dates. The scripts derive customer histories and labels locally.

## Code and expected results

- development.py builds 90-day purchase histories and 30-day outcomes.
- networks.py implements regularized logistic regression and two-hidden-layer networks in NumPy.
- run_validation.py fits the March–May models, compares them with constant and recency baselines, and repeats the analysis after removing duplicate lines.
- scoring.py computes probability and ranking metrics. figures.py and draw.py produce the report figures.
- evaluate_fixed.py reloads the fitted parameters and verifies that all validation forecasts and scores match the development decision. Its default mode uses development data only.
- verify_validation.py checks gradients, date boundaries, reconstructed features, predictions, metrics and paired customer bootstrap intervals.

Generated files appear under results/development. Use main/scores.csv for the report table (month 0 pools June–August), main/monthly.pdf and main/curve.pdf for the figures, and main/state.json for the fitted parameters and interval. The deduplicated directory contains the sensitivity analysis. Timings vary by machine.

Across 5,953 validation rows, pooled Brier selects the network (0.182363) over logistic regression (0.182473). The paired interval includes zero. These are validation results. The report describes limitations and discloses AI assistance.

