import numpy as np
import pandas as pd
from model import init, loss_grad, metrics, cohort

x = np.array([[1.,0.,-1.],[0.,2.,1.],[-1.,1.,.3]])
y = np.array([1.,0.,1.])
for net in (False,True):
    w = init(net)
    loss, gradients = loss_grad(x,y,w)
    errors = []
    for a,g in zip(w,gradients):
        for i in np.ndindex(a.shape):
            old = a[i]
            a[i] = old+1e-5
            plus = loss_grad(x,y,w)[0]
            a[i] = old-1e-5
            minus = loss_grad(x,y,w)[0]
            a[i] = old
            errors.append(abs((plus-minus)/2e-5-g[i]))
    assert max(errors)<1e-7
    print(len(errors),"parameters, max gradient error",max(errors))
    assert loss_grad(x,y,[a-.1*g for a,g in zip(w,gradients)])[0]<loss
m = metrics(y,np.full(3,.5))
assert np.allclose([m["brier"],m["AP"],m["top10"]],[.25,2/3,2/3])
t = pd.Timestamp("2011-06-01")
d = pd.DataFrame(dict(CustomerID=[1,1,2,2,3,3],InvoiceNo=list("abcdef"),
    InvoiceDate=t+pd.to_timedelta([-90,0,-1,30,-91,29],unit="D"),amount=1.))
a = cohort(d,6)
assert list(a.index)==[1,2] and list(a.days)==[90,1] and list(a.y)==[1,0]
assert (a.spend==1).all()
print("Boundary and tie checks passed")
