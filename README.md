# Will a customer buy again within 30 days?

[IEEE validation report](summary.pdf) · [Chinese math and code walkthrough](METHODS_ZH.md) · [Submission checklist](FINAL_CHECKLIST_ZH.md) · [GitHub instructions](GITHUB_ZH.md)

## Current experiment

Development only. March–May 2011 train the models. Pooled June–August Brier selects the two-hidden-layer network (8,4 units, L2 0.001). Its score of 0.182363 narrowly improves on logistic regression (0.182473). The paired customer interval for the difference includes zero. September–November remain reserved. No test score is reported. Codex assisted with implementation, execution, verification, figures and drafting. Review the work independently and follow course AI rules.

## Reproduce from the repository root

Use Python 3.12. On Windows PowerShell run these commands in order. On Unix use .venv/bin/python in place of the Windows interpreter path.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
    .\.venv\Scripts\python.exe run_validation.py --refresh
    .\.venv\Scripts\python.exe verify_validation.py

The lock records the tested Windows environment. requirements.txt lists direct dependencies. No credentials or pretrained weights are needed. The raw ZIP and attribution are below. If restoring the ZIP, preserve its filename and SHA-256. The refresh option rebuilds the ignored local cache. Re-running replaces generated development files. Use a fresh clone for comparison. The workbook spans the full year. The reader scans dates and admits only records before August 31. The entry point has no test mode.

- development.py verifies the archive, filters purchases and constructs six monthly snapshots.
- networks.py implements penalized logistic regression and two-hidden-layer backpropagation in NumPy.
- run_validation.py fixes the search, fits models, resamples customers and repeats after exact deduplication.
- scoring.py computes tie-aware metrics. figures.py and draw.py generate the two vector figures. Install Poppler for optional PNG previews.
- verify_validation.py checks gradients, time boundaries, reconstructed features, saved predictions, scores, curves and bootstrap limits.

## Outputs and report

Use results/development/main for the primary analysis and results/development/deduplicated for sensitivity. audit.json describes development-period cleaning. scores.csv gives the report table (month 0 pools all validation rows). candidates.csv and history.csv record tuning and optimization. state.json stores scaling, weights, baseline rates and paired interval. predictions.csv contains validation rows. curve.csv supplies the recency plot. timing.csv measures machine-dependent CPU seconds. Fitting happens once per candidate. Monthly times cover prediction on prepared inputs. Do not expect identical timings. Floating-point rounding and PDF rendering can vary across systems.

Compile summary.tex twice with pdflatex from this directory (IEEEtran, graphicx, Times fonts). The included unmodified class comes from CTAN and retains its own license. The PDF is a validation draft pending author details, independent review and later test evaluation. Its tables are typeset from the saved scores. Check them after changing the experiment.

Legacy files model.py, checks.py, LEARN_ZH.md and the top-level results outside development describe earlier exercises or the proposal. Their scores do not select the formal model. They are unnecessary for the commands above. The optional historical pilot below reads the full workbook for the original data audit. Skip it for development-only reproduction.

## Proposal pilot and provenance

## Data and attribution

`data/online-retail.zip` is an unmodified copy of the archive distributed by UCI. Download it from the [UCI dataset page](https://archive.ics.uci.edu/dataset/352/online+retail) if needed. The working copy has SHA-256:

```text
f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b
```

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [10.24432/C5BW33](https://doi.org/10.24432/C5BW33). Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Reproduce from the repository root

The pilot was verified using Python 3.12.14. On Windows PowerShell:

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
Get-FileHash data/online-retail.zip -Algorithm SHA256
& .\.venv\Scripts\python.exe proposal_pilot.py data/online-retail.zip |
    Set-Content -Encoding utf8 results/local-pilot.json
& .\.venv\Scripts\python.exe plot_pilot.py results/local-pilot.json results/local-figure.svg
```

On macOS/Linux use `.venv/bin/python` and redirect the pilot's output to `results/local-pilot.json`. Compare the new JSON with [the recorded output](results/pilot.json). Open the generated SVG in a browser. [The recorded chart](results/repurchase-by-recency.svg) uses the same observations as proposal Figure 1.

The script reads the original Excel workbook and counts missing IDs, cancellation codes, and duplicate lines. It selects dated positive-price, positive-quantity rows with a customer ID and without a cancellation code. For the pilot it counts orders by customer, invoice, and timestamp. It estimates repurchase rates by recency group using the March, April, and May cutoffs and scores them on the June 1 cutoff. The number of customers is 1,959, with 635 repeat buyers in the next 30 days. The recency and constant baselines have Brier scores of approximately 0.2141 and 0.2192, respectively.

The data audit counts 18,562 distinct customer/invoice/timestamp combinations. There are 18,532 distinct customer/invoice pairs because 30 pairs have more than one timestamp. Keep this distinction when interpreting the preliminary audit or defining purchase frequency for the final models.

The pilot script and proposal draft were produced with Codex assistance. The project author should review, rerun, and disclose actual AI use under the course requirements.




