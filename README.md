# Predicting 30-day customer repurchase

[Read the report](summary.pdf). Yujie Xia, MAS, University of Michigan. DATASCI 507. The project predicts which recent customers will purchase again within 30 days.

## Reproduce the analysis

Use Python 3.12. From the repository root, run the following in PowerShell.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
    .\.venv\Scripts\python.exe run_validation.py --refresh
    .\.venv\Scripts\python.exe verify_validation.py
    .\.venv\Scripts\python.exe evaluate_fixed.py --held-out

On macOS or Linux, use python3 to create the environment and .venv/bin/python for subsequent commands. The analysis generates PDF figures directly. Poppler is optional for PNG previews. No account, pretrained weights or previous outputs are needed.

## Data

D. Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original archive is included unchanged at data/online-retail.zip. The loader checks its SHA-256 before processing. The development run excludes test dates. The evaluation command first replays validation and then scores the fixed models on September–November 2011. The scripts derive customer histories and labels locally.

## Code and expected results

- development.py builds 90-day purchase histories and 30-day outcomes.
- networks.py implements regularized logistic regression and two-hidden-layer networks in NumPy.
- run_validation.py fits the March–May models, compares them with constant and recency baselines, and repeats the analysis after removing duplicate lines.
- scoring.py computes probability and ranking metrics. figures.py and draw.py produce the report figures.
- evaluate_fixed.py reloads the fitted parameters and verifies that all validation forecasts and scores match the development decision. Its default mode uses development data only.
- verify_validation.py checks gradients, date boundaries, reconstructed features, predictions, metrics and paired customer bootstrap intervals.

Development files appear under results/development. Use main/scores.csv for the report table (month 0 pools June–August), main/monthly.pdf and main/curve.pdf for the figures, and main/state.json for the fitted parameters and interval. The deduplicated directory contains the sensitivity analysis. Timings vary by machine.

Across 5,953 validation rows, pooled Brier selects the network (0.182363) over logistic regression (0.182473). The paired interval includes zero. The selection rule, candidate grid and fitted parameters were fixed on the development data before the September–November months were scored. evaluate_fixed.py enforces this in code: it refuses to run unless the saved development decision matches, replays validation first, and never refits or retunes the models on test data.

Under results/held_out, scores.csv contains the test table (month 0 pools all three months), summary.json gives the paired customer bootstrap interval for network minus logistic Brier, and monthly_rates.pdf compares the mean network forecast with observed repurchase. Predictions and CPU timing are also saved. The generated results directory is included in the repository, so every table, figure and prediction file can be viewed directly on GitHub, and the commands above regenerate it from the raw data. CPU timing files reflect the machine that produced them.

Expected pooled test Brier scores across 6,535 rows are 0.243627 (constant), 0.240798 (recency), 0.212346 (logistic) and 0.211796 (network). The network predicted 32.28% on average, below the observed 38.90%. See the report for interpretation, limitations and AI disclosure.

## Repository history

The analysis was developed locally and uploaded to GitHub after it was finished, so the commit history reflects the upload rather than the development timeline. The procedure above is enforced by the code itself rather than by the commit timestamps.


