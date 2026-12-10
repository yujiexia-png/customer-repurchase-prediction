"""Shared preprocessing. Default development access ends on August 30, 2011."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import pandas as pd
import openpyxl

END = pd.Timestamp("2011-08-31")
HASH = "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b"
FEATURES = ["days", "orders", "spend"]


def read(cache=True):
    archive = Path("data/online-retail.zip")
    if sha256(archive.read_bytes()).hexdigest() != HASH:
        raise ValueError("Unexpected UCI archive")
    key = sha256(Path(__file__).read_bytes()).hexdigest()[:12]
    path = Path(".cache") / ("development-" + key + ".csv")
    if cache and path.exists():
        return pd.read_csv(path, parse_dates=["date"], dtype={"invoice":str},
                           float_precision="round_trip")
    out = read_before(archive, END)
    path.parent.mkdir(exist_ok=True)
    out.to_csv(path,index=False)
    return out


def read_before(archive,end):
    with ZipFile(archive) as z, z.open("Online Retail.xlsx") as f:
        book = openpyxl.load_workbook(f, read_only=True, data_only=True)
        rows = book.active.values
        names = next(rows)
        assert names[4] == "InvoiceDate"
        # The single workbook spans all months. Keep only rows before the requested exclusive end.
        raw = pd.DataFrame((r for r in rows if r[4] and r[4] < end), columns=names)
        book.close()
    keep = (raw.CustomerID.notna() & (raw.Quantity > 0) & (raw.UnitPrice > 0)
            & ~raw.InvoiceNo.astype(str).str.upper().str.startswith("C"))
    d = raw.loc[keep]
    out = pd.DataFrame(dict(customer=d.CustomerID.astype(int), invoice=d.InvoiceNo.astype(str),
                            date=d.InvoiceDate, amount=d.Quantity*d.UnitPrice,
                            duplicate=d.duplicated()))
    return out

def snapshot(d,m):
    if m not in range(3,9) or d.date.max() >= END:
        raise ValueError("Only March-August development cutoffs are allowed")
    return build_rows(d,m)

def build_rows(d,m):
    t = pd.Timestamp(2011,m,1)
    day = pd.Timedelta(days=1)
    h = d[d.date.between(t-90*day,t,inclusive="left")]
    f = d[d.date.between(t,t+30*day,inclusive="left")]
    a = h.groupby("customer").agg(last=("date","max"),spend=("amount","sum"))
    # Match the proposal's event definition, even for invoices with multiple timestamps.
    a["orders"] = h.drop_duplicates(["customer","invoice","date"]).groupby("customer").size()
    a["days"] = (t-a.pop("last").dt.normalize()).dt.days
    a["y"] = a.index.isin(f.customer).astype(float)
    a["month"] = m
    return a.reset_index()

