import numpy as np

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



