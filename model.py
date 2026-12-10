"""Run from repository root. Archived practice run. Test mode is disabled."""
import argparse, hashlib, json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

OUT = Path("results")
FEATURES = ["days", "invoices", "spend"]


def read():
    path = Path("data/online-retail.zip")
    if hashlib.sha256(path.read_bytes()).hexdigest() != "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b":
        raise ValueError("Archive differs from the documented UCI release")
    with ZipFile(path) as z, z.open("Online Retail.xlsx") as f:
        d = pd.read_excel(f)
    keep = (d.CustomerID.notna() & d.InvoiceDate.notna() &
            ~d.InvoiceNo.astype(str).str.upper().str.startswith("C") &
            (d.Quantity > 0) & (d.UnitPrice > 0))
    d = d.loc[keep].copy()
    d["amount"] = d.Quantity * d.UnitPrice
    return d


def cohort(d, month):
    t = pd.Timestamp(2011, month, 1)
    day = pd.Timedelta(days=1)
    h = d[d.InvoiceDate.between(t-90*day, t, inclusive="left")]
    future = d[d.InvoiceDate.between(t, t+30*day, inclusive="left")]
    a = h.groupby("CustomerID").agg(last=("InvoiceDate","max"),
        invoices=("InvoiceNo","nunique"), spend=("amount","sum"))
    a["days"] = (t-a.pop("last").dt.normalize()).dt.days
    a["y"] = a.index.isin(future.CustomerID).astype(float)
    a["month"] = month
    return a


def init(net):
    if not net:
        return [np.zeros(3), np.zeros(1)]
    rng = np.random.default_rng(507)
    return [rng.normal(size=(3,4))/np.sqrt(3), np.zeros(4),
            rng.normal(size=4)/2, np.zeros(1)]


def forward(x, w):
    # Each row is one customer at one cutoff. Hidden shape is (n,4).
    h = x if len(w)==2 else np.tanh(x @ w[0] + w[1])
    z = h @ w[-2] + w[-1]
    return h, z, np.exp(-np.logaddexp(0, -z))


def loss_grad(x, y, w):
    h, z, p = forward(x,w)
    loss = np.mean(np.logaddexp(0,z)-y*z)
    delta = (p-y)/len(y)  # derivative of mean binary cross entropy
    grad = [h.T @ delta, np.array([delta.sum()])]
    if len(w)>2:
        hidden = delta[:,None]*w[-2]*(1-h*h)
        grad = [x.T @ hidden, hidden.sum(axis=0)] + grad
    return loss, grad


def fit(x,y,net):
    w = init(net)
    for step in range(2000):
        loss, grad = loss_grad(x,y,w)
        if step in (0,99,1999):
            print("network" if net else "logistic", step+1, loss)
        w = [v-0.1*g for v,g in zip(w,grad)]
    return w


def metrics(y,p):
    # Group tied scores for AP. Fractionally include ties at the top-decile cutoff.
    order = np.argsort(-p)
    s, labels = p[order], y[order]
    ends = np.r_[np.flatnonzero(np.diff(s)),len(s)-1]
    tp = labels.cumsum()[ends]
    ap = np.sum(np.diff(np.r_[0,tp])*tp/(ends+1))/y.sum() if y.sum() else 0.
    k = int(np.ceil(len(y)/10))
    above, tied = p>s[k-1], p==s[k-1]
    top = (y[above].sum()+(k-above.sum())*y[tied].mean())/k
    return dict(n=len(y), positives=int(y.sum()), brier=float(np.mean((p-y)**2)),
                AP=float(ap), top10=float(top))


def evaluate(a, transform, models, base):
    y = a.y.to_numpy()
    x = transform(a)
    preds = {"Constant":np.full(len(y),base)}
    preds.update({name:forward(x,w)[2] for name,w in models.items()})
    result = {}
    for m in [0,*sorted(a.month.unique())]:
        mask = np.ones(len(y),bool) if not m else a.month.to_numpy()==m
        result[str(m)] = {name:metrics(y[mask],p[mask]) for name,p in preds.items()}
    # Paired cluster bootstrap: resample IDs and keep all their rows together.
    diff = (preds["Network"]-y)**2-(preds["Logistic"]-y)**2
    ids = pd.factorize(a.index)[0]
    sums, sizes = np.bincount(ids,weights=diff), np.bincount(ids)
    rng = np.random.default_rng(507)
    draws = []
    for _ in range(2000):
        i = rng.integers(len(sizes),size=len(sizes))
        draws.append(sums[i].sum()/sizes[i].sum())
    result["difference"] = [float(diff.mean()),*np.percentile(draws,[2.5,97.5]).tolist()]
    return result


def main(final):
    OUT.mkdir(exist_ok=True)
    d = read()
    def months(start):
        return pd.concat([cohort(d,m) for m in range(start,start+3)])
    train, val = months(3), months(6)
    assert len(val[val.month==6])==1959 and val[val.month==6].y.sum()==635
    u = np.log1p(train[FEATURES].to_numpy())
    mean, sd = u.mean(0), u.std(0)
    def transform(a):
        return (np.log1p(a[FEATURES].to_numpy())-mean)/sd
    models = {name:fit(transform(train),train.y.to_numpy(),net)
              for name,net in [('Logistic',False),('Network',True)]}
    v = evaluate(val,transform,models,train.y.mean())
    winner = min(models,key=lambda name:v["0"][name]["brier"])
    record = dict(train_n=len(train),train_rate=train.y.mean(),winner=winner,validation=v)
    print(record)
    lock = OUT/"validation.json"
    if final:
        old = json.loads(lock.read_text())
        if old["winner"]!=winner or any(abs(old["validation"]["0"][k]["brier"]-v["0"][k]["brier"])>1e-10 for k in models):
            raise ValueError("Validation differs from saved run")
        test = evaluate(months(9),transform,models,train.y.mean())
        (OUT/"test.json").write_text(json.dumps(test,indent=2))
        print(test)
    else:
        lock.write_text(json.dumps(record,indent=2))
    grid = pd.DataFrame(dict(days=np.arange(1,91),invoices=1,spend=200.))
    for name,w in models.items():
        grid[name] = forward(transform(grid),w)[2]
    grid.to_csv(OUT/"curve.csv",index=False)
    from draw import plot
    plot(grid)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final",action="store_true")
    args = parser.parse_args()
    if args.final:
        parser.error("Reserved months are closed. Use run_validation.py for development.")
    main(False)

