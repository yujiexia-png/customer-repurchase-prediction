"""Independent development checks. Run after run_validation.py, without Python -O."""
import json,math
from collections import Counter,defaultdict
from datetime import date
from pathlib import Path
import numpy as np
import pandas as pd
from development import read,snapshot
from networks import initialize,objective
from scoring import metrics

ROOT = Path("results/development")
close = np.testing.assert_allclose


def gradients():
    rng = np.random.default_rng(123)
    x = rng.normal(size=(11,3))
    y = rng.integers(2,size=11)
    for shape in [(),(4,2),(8,4)]:
        w = initialize(shape)
        for a in w:
            a += rng.normal(size=a.shape)*.1
        loss,g = objective(x,y,w,.017)
        errors = []
        for a,b in zip(w,g):
            for i in np.ndindex(a.shape):
                old = a[i]
                a[i] = old+1e-5
                hi = objective(x,y,w,.017)[0]
                a[i] = old-1e-5
                lo = objective(x,y,w,.017)[0]
                a[i] = old
                errors.append(abs((hi-lo)/2e-5-b[i]))
        assert max(errors)<1e-7
        assert objective(x,y,[a-.01*b for a,b in zip(w,g)],.017)[0]<loss
        print(shape,len(errors),"max absolute gradient error",max(errors))


def boundaries():
    t = pd.Timestamp("2011-06-01")
    d = pd.DataFrame(dict(customer=[1,1,2,2,3,3],invoice=list("abcdef"),
        date=t+pd.to_timedelta([-90,0,-1,30,-91,29],unit="D"),amount=1.))
    a = snapshot(d,6)
    assert list(a.customer)==[1,2] and list(a.days)==[90,1] and list(a.y)==[1,0]
    try:
        snapshot(d,9)
    except ValueError:
        pass
    else:
        raise AssertionError("September allowed")
    m = metrics(np.array([1.,0.,1.]),np.full(3,.5))
    close([m["brier"],m["AP"],m["top10"]],[.25,2/3,2/3])


def independent_rows(d,months=range(3,9)):
    # Calendar arithmetic and Python sets, independent of pandas groupby and snapshot.
    records = list(d[["customer","invoice","date","amount"]].itertuples(index=False,name=None))
    rows = []
    for m in months:
        t = date(2011,m,1)
        hist = defaultdict(list)
        future = set()
        for customer,invoice,stamp,amount in records:
            age = (t-stamp.date()).days
            if 1<=age<=90:
                hist[customer].append((age,invoice,stamp,amount))
            elif -29<=age<=0:
                future.add(customer)
        for customer,h in sorted(hist.items()):
            rows.append((customer,m,min(r[0] for r in h),len({r[1:3] for r in h}),
                         math.fsum(r[3] for r in h),int(customer in future)))
    return pd.DataFrame(rows,columns=["customer","month","days","orders","spend","y"])


def scores(y,p):
    groups = defaultdict(list)
    for label,prob in zip(y,p):
        groups[prob].append(label)
    n = math.ceil(len(y)*.1)
    seen = hits = ap = top = 0
    for prob in sorted(groups,reverse=True):
        group = groups[prob]
        count = sum(group)
        top += count*min(len(group),max(0,n-seen))/len(group)
        seen += len(group)
        hits += count
        ap += count*hits/seen
    return math.fsum((a-b)**2 for a,b in zip(y,p))/seen,ap/hits,top/n


def verify(d,tag):
    folder = ROOT/tag
    state = json.loads((folder/"state.json").read_text())
    a = independent_rows(d)
    tr,va = a[a.month<6],a[a.month>=6]
    pred = pd.read_csv(folder/"predictions.csv",float_precision="round_trip")
    close(pred[va.columns],va,rtol=1e-12)
    cols = ["days","orders","spend"]
    u = np.log1p(tr[cols].to_numpy())
    close(state["mean"],u.mean(0))
    close(state["sd"],u.std(0))
    close(pred.Constant,tr.y.mean())
    group = lambda day: sum(day>k for k in (7,30,60))
    rates = tr.groupby(tr.days.map(group)).y.mean()
    close(pred.Recency,va.days.map(group).map(rates))
    candidates = pd.read_csv(folder/"candidates.csv")
    curve = pd.read_csv(folder/"curve.csv")
    for name in ["Logistic","Network"]:
        c = candidates[candidates.candidate.str.startswith(name)].sort_values("brier").iloc[0]
        assert c.candidate==state[name]["candidate"]
        close(c.brier,np.mean((pred[name]-pred.y)**2))
        w = [np.array(v) for v in state[name]["params"]]
        for data in [pred,curve]:
            h = (np.log1p(data[cols].to_numpy())-u.mean(0))/u.std(0)
            if name=="Network":
                h = np.tanh(np.tanh(h@w[0]+w[1])@w[2]+w[3])
            close(data[name],1/(1+np.exp(-(h@w[-2]+w[-1]).ravel())),atol=1e-12)
    for r in pd.read_csv(folder/"scores.csv").itertuples():
        part = pred if not r.month else pred[pred.month==r.month]
        assert len(part)==r.n and part.y.sum()==r.positives
        close(scores(part.y,part[r.model]),[r.brier,r.AP,r.top10],atol=1e-12)
        if r.month==6 and r.model=="Recency":
            close(r.brier,.21411633784257686)
    diff = (pred.Network-pred.y)**2-(pred.Logistic-pred.y)**2
    ids = np.unique(pred.customer,return_inverse=True)[1]
    sums = np.bincount(ids,weights=diff)
    sizes = np.bincount(ids)
    rng = np.random.default_rng(507)
    draws = []
    for _ in range(2000):
        counts = np.bincount(rng.choice(len(sums),len(sums)),minlength=len(sums))
        draws.append((counts@sums)/(counts@sizes))
    close(state["difference_and_interval"],[diff.mean(),*np.quantile(draws,[.025,.975])],atol=1e-12)
    assert state["selected"]==("Network" if diff.mean()<0 else "Logistic")
    print(tag,"verified features, predictions, curves, monthly and pooled scores, bootstrap")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    gradients()
    boundaries()
    d = read()
    verify(d,"main")
    verify(d[~d.duplicate],"deduplicated")

