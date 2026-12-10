"""Run from the project root. No test mode exists in this entry point."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[name] = "1"
import argparse,json,time
from pathlib import Path
import numpy as np
import pandas as pd
from development import read,snapshot,FEATURES,END
from networks import train,forward
from scoring import metrics

OUT = Path("results/development")
BINS = [7,30,60]
# Fixed budget and grid. Within ties prefer first candidate, then logistic.
GRID = [((),v) for v in (.0001,.001,.01)] + [
    (width,v) for width in ((4,2),(8,4)) for v in (.0001,.001)]
NAMES = ["Constant","Recency","Logistic","Network"]


def bins(a):
    return np.searchsorted(BINS,a.days)


def bootstrap(a):
    diff = (a.Network-a.y)**2-(a.Logistic-a.y)**2
    groups = diff.groupby(a.customer).agg(["sum","size"]).to_numpy()
    rng = np.random.default_rng(507)
    draws = []
    for _ in range(2000):
        total,n = groups[rng.integers(len(groups),size=len(groups))].sum(axis=0)
        draws.append(total/n)
    return [float(diff.mean()),*np.percentile(draws,[2.5,97.5]).tolist()]


def experiment(d,tag):
    folder = OUT/tag
    folder.mkdir(parents=True,exist_ok=True)
    a = pd.concat([snapshot(d,m) for m in range(3,9)],ignore_index=True)
    assert a.days.between(1,90).all() and not a.duplicated(["month","customer"]).any()
    tr = a[a.month<6]
    va = a[a.month>=6].copy()
    assert len(tr)==5349 and len(va)==5953 and va.y.sum()==1895
    u = np.log1p(tr[FEATURES].to_numpy())
    mu,sd = u.mean(0),u.std(0)
    def transform(frame):
        return (np.log1p(frame[FEATURES].to_numpy())-mu)/sd
    x,v = transform(tr),transform(va)
    y = tr.y.to_numpy()
    rates = np.bincount(bins(tr),weights=y)/np.bincount(bins(tr))
    va["Constant"] = y.mean()
    va["Recency"] = rates[bins(va)]
    candidates,history,timing,best = [],[],[],{}
    for widths,lam in GRID:
        name = "Network" if widths else "Logistic"
        key = name+("-"+"x".join(map(str,widths)) if widths else "")+"-L2="+str(lam)
        start = time.process_time()
        params,trace = train(x,y,widths,lam)
        timing.append(dict(task=key,month="fit",cpu_seconds=time.process_time()-start))
        p = forward(v,params)[2]
        score = float(np.mean((p-va.y.to_numpy())**2))
        assert np.isfinite(score)
        candidates.append(dict(candidate=key,brier=score))
        history.extend(dict(candidate=key,**row) for row in trace)
        if name not in best or score<best[name][0]:
            best[name] = score,key,params
    grid = pd.DataFrame(dict(days=np.arange(1,91),orders=1,spend=200.))
    state = dict(features=FEATURES,mean=mu.tolist(),sd=sd.tolist(),
                 constant=float(y.mean()),rates=rates.tolist(),bins=BINS)
    for name,(_,key,params) in best.items():
        state[name] = dict(candidate=key,params=[w.tolist() for w in params])
        va[name] = forward(v,params)[2]
        grid[name] = forward(transform(grid),params)[2]
    scores = []
    for month in [6,7,8,0]:
        part = va if not month else va[va.month==month]
        for name in NAMES:
            scores.append(dict(month=month,model=name,**metrics(part.y.to_numpy(),part[name].to_numpy())))
            if month:
                # Average repeated calls because OS CPU timers can be coarse.
                data = transform(part)
                def predict():
                    if name=="Constant":
                        return np.full(len(part),y.mean())
                    if name=="Recency":
                        return rates[bins(part)]
                    return forward(data,best[name][2])[2]
                reps = 100
                while True:
                    start = time.process_time()
                    for _ in range(reps):
                        predict()
                    elapsed = time.process_time()-start
                    if elapsed >= .125:
                        break
                    reps *= 2
                timing.append(dict(task=name,month=month,cpu_seconds=elapsed/reps))
    state["selected"] = min(best,key=lambda k:best[k][0])
    state["difference_and_interval"] = bootstrap(va)
    state["validation_customers"] = int(va.customer.nunique())
    state["train_rows"] = len(tr)
    state["mean_history_spend"] = float(a.spend.mean())
    for key,rows in dict(scores=scores,candidates=candidates,history=history,
                         timing=timing,curve=grid,predictions=va).items():
        pd.DataFrame(rows).to_csv(folder/(key+".csv"),index=False)
    (folder/"state.json").write_text(json.dumps(state,indent=2))
    print(tag,state["selected"],state["difference_and_interval"],state["mean_history_spend"])
    print(pd.DataFrame(scores).tail(4).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh",action="store_true",help="Rebuild local cache from verified ZIP")
    args = parser.parse_args()
    d = read(not args.refresh)
    assert d.date.max()<END and d.date.max()>=pd.Timestamp("2011-08-30")
    counts = d.groupby(["customer","invoice"]).date.nunique()
    audit = dict(lines=len(d),duplicates=int(d.duplicate.sum()),invoice_pairs=len(counts),
                 events=int(counts.sum()),multiple_times=int((counts>1).sum()))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)
    experiment(d,"main")
    experiment(d[~d.duplicate],"deduplicated")
    from figures import render
    render(OUT)


if __name__=="__main__":
    main()

