"""Evaluate fixed development fits. Default action only replays validation."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from development import FEATURES, HASH, build_rows, read, read_before
from networks import forward
from run_validation import bootstrap, NAMES
from scoring import metrics
from verify_validation import independent_rows, scores

DEV = Path("results/development/main")


def frozen():
    state = json.loads((DEV/"state.json").read_text())
    if (state["selected"] != "Network" or state["features"] != FEATURES
        or state["Network"]["candidate"] != "Network-8x4-L2=0.001"
        or state["Logistic"]["candidate"] != "Logistic-L2=0.001"):
        raise ValueError("The development decision differs from commit cd939c1")
    return state


def predict(a,state,name):
    if name=="Constant":
        return np.full(len(a),state["constant"])
    if name=="Recency":
        return np.array(state["rates"])[np.searchsorted(state["bins"],a.days)]
    x = (np.log1p(a[FEATURES].to_numpy())-state["mean"])/state["sd"]
    return forward(x,[np.array(w) for w in state[name]["params"]])[2]


def evaluate(d,months,state):
    a = pd.concat([build_rows(d,m) for m in months],ignore_index=True)
    independent = independent_rows(d,months)
    np.testing.assert_allclose(a[independent.columns],independent,rtol=1e-12)
    for name in NAMES:
        a[name] = predict(a,state,name)
        if not a[name].between(0,1).all():
            raise ValueError("Invalid probability")
    rows,times = [],[]
    for m in [*months,0]:
        b = a[a.month==m] if m else a
        y = b.y.to_numpy()
        for name in NAMES:
            p = b[name].to_numpy()
            r = metrics(y,p)
            np.testing.assert_allclose([r["brier"],r["AP"],r["top10"]],
                                       scores(y,p),atol=1e-12)
            rows.append(dict(month=m,model=name,**r))
            if m:
                reps = 50
                while True:
                    start = time.process_time()
                    for _ in range(reps):
                        predict(b,state,name)
                    elapsed = time.process_time()-start
                    if elapsed>=.125:
                        break
                    reps *= 2
                times.append(dict(month=m,model=name,cpu_seconds=elapsed/reps))
    info = dict(selected_before_evaluation=state["selected"],
                customers=int(a.customer.nunique()),difference_and_interval=bootstrap(a))
    return a,pd.DataFrame(rows),pd.DataFrame(times),info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--held-out",action="store_true",help="Explicitly evaluate September-November")
    args = parser.parse_args()
    state = frozen()
    # Prove that saved parameters reproduce all published development forecasts first.
    a,s,_,info = evaluate(read(),range(6,9),state)
    ref = pd.read_csv(DEV/"predictions.csv")
    np.testing.assert_allclose(a[ref.columns],ref,atol=1e-12)
    expected = pd.read_csv(DEV/"scores.csv")
    if not s[["month","model"]].equals(expected[["month","model"]]):
        raise ValueError("Score rows differ")
    np.testing.assert_allclose(s.iloc[:,2:],expected.iloc[:,2:],atol=1e-12)
    np.testing.assert_allclose(info["difference_and_interval"],state["difference_and_interval"])
    np.testing.assert_allclose(s.loc[s.month==0,"brier"],
        [.21703704039017455,.2121716361293975,.18247294769448366,.18236308192931744],atol=1e-10,rtol=0)
    print("Fixed model validation replay passed.")
    if not args.held_out:
        return
    archive = Path("data/online-retail.zip")
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=HASH:
        raise ValueError("Wrong UCI archive")
    d = read_before(archive,pd.Timestamp("2011-12-01"))
    if d.date.max()<pd.Timestamp("2011-11-30"):
        raise ValueError("Incomplete follow-up")
    a,s,t,info = evaluate(d,range(9,12),state)
    folder = Path("results/held_out")
    folder.mkdir(parents=True,exist_ok=True)
    for name,frame in [("predictions",a),("scores",s),("timing",t)]:
        frame.to_csv(folder/(name+".csv"),index=False)
    (folder/"summary.json").write_text(json.dumps(info,indent=2))
    from figures import held_out_plot
    held_out_plot(a,folder)
    print(s.to_string(index=False),info)


if __name__=="__main__":
    main()

