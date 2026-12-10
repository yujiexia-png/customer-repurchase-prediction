"""Reproduce the proposal's recency pilot with pandas and NumPy."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd


def snapshot(orders, date):
    cutoff = pd.Timestamp(date)
    history = orders[orders.date.between(
        cutoff - pd.Timedelta(days=90), cutoff, inclusive="left"
    )]
    last_order = history.groupby("customer").date.max()
    future = orders[orders.date.between(
        cutoff, cutoff + pd.Timedelta(days=30), inclusive="left"
    )]
    return pd.DataFrame({
        "recency": (cutoff - last_order.dt.normalize()).dt.days,
        "repeat": last_order.index.isin(future.customer),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Official UCI Online Retail ZIP")
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        workbook = next(name for name in archive.namelist() if name.endswith(".xlsx"))
        with archive.open(workbook) as stream:
            raw = pd.read_excel(stream, engine="openpyxl")
    canceled = raw.InvoiceNo.astype(str).str.upper().str.startswith("C")
    valid = (raw.CustomerID.notna() & raw.InvoiceDate.notna()
             & ~canceled & (raw.Quantity > 0) & (raw.UnitPrice > 0))
    orders = (raw.loc[valid, ["CustomerID", "InvoiceNo", "InvoiceDate"]]
              .rename(columns={"CustomerID": "customer", "InvoiceNo": "invoice",
                               "InvoiceDate": "date"})
              .drop_duplicates())
    train = pd.concat([snapshot(orders, d) for d in
                       ("2011-03-01", "2011-04-01", "2011-05-01")])
    validation = snapshot(orders, "2011-06-01")
    bins = [0, 7, 30, 60, 90]
    training_bins = pd.cut(train.recency, bins)
    rates = train.groupby(training_bins, observed=True).repeat.mean()
    validation_bins = pd.cut(validation.recency, bins)
    probabilities = validation_bins.map(rates).astype(float)
    y = validation.repeat.astype(float)
    groups = validation.groupby(validation_bins, observed=True).repeat.agg(["size", "sum", "mean"])
    assert not probabilities.isna().any()
    print(json.dumps(dict(
        sha256=hashlib.sha256(args.archive.read_bytes()).hexdigest(),
        rows=len(raw), missing_id=int(raw.CustomerID.isna().sum()),
        canceled=int(canceled.sum()), nonpositive_qty=int((raw.Quantity <= 0).sum()),
        nonpositive_price=int((raw.UnitPrice <= 0).sum()),
        exact_duplicates=int(raw.duplicated().sum()), retained_lines=int(valid.sum()),
        orders=len(orders), customers=orders.customer.nunique(),
        first=str(raw.InvoiceDate.min()), last=str(raw.InvoiceDate.max()),
        train_n=len(train), train_rate=float(train.repeat.mean()),
        validation_n=len(y), validation_rate=float(y.mean()),
        constant_brier=float(np.mean((y - train.repeat.mean()) ** 2)),
        recency_brier=float(np.mean((y - probabilities) ** 2)),
        groups=[dict(bin=str(k), n=int(v["size"]), positives=int(v["sum"]),
                     rate=float(v["mean"])) for k, v in groups.iterrows()],
    ), indent=2))


if __name__ == "__main__":
    main()
