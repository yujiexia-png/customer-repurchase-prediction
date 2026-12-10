"""NumPy binary classifiers. Each pair of arrays represents weights and biases."""
import numpy as np


def initialize(widths, seed=507):
    rng = np.random.default_rng(seed)
    sizes = (3, *widths, 1)
    params = []
    for a,b in zip(sizes,sizes[1:]):
        w = rng.normal(size=(a,b))*np.sqrt(2/(a+b)) if widths else np.zeros((a,b))
        params.extend([w,np.zeros(b)])
    return params


def forward(x,params):
    activations = [x]
    for i in range(0,len(params)-2,2):
        activations.append(np.tanh(activations[-1] @ params[i] + params[i+1]))
    z = (activations[-1] @ params[-2] + params[-1]).ravel()
    p = np.exp(-np.logaddexp(0,-z))
    return activations,z,p


def objective(x,y,params,lam):
    a,z,p = forward(x,params)
    loss = np.mean(np.logaddexp(0,z)-y*z)
    loss += lam/2 * sum(np.sum(w*w) for w in params[::2])
    delta = ((p-y)/len(y))[:,None]
    grad = [None]*len(params)
    for layer in reversed(range(len(a))):
        i = 2*layer
        w = params[i]
        grad[i] = a[layer].T @ delta + lam*w
        grad[i+1] = delta.sum(axis=0)
        if layer:
            delta = (delta @ w.T)*(1-a[layer]**2)
    return loss,grad


def train(x,y,widths,lam,steps=2000,rate=.1):
    params = initialize(widths)
    trace = []
    for step in range(steps+1):
        loss,grad = objective(x,y,params,lam)
        if step % 100 == 0 or step == steps:
            norm = np.sqrt(sum(np.sum(g*g) for g in grad))
            trace.append(dict(step=step,loss=loss,gradient_norm=norm))
        if step < steps:
            params = [w-rate*g for w,g in zip(params,grad)]
    return params,trace
