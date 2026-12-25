"""Tiny Levenberg-Marquardt least squares (numpy only), same call shape as scipy's least_squares."""
import numpy as np
from types import SimpleNamespace
def least_squares(f,x0,x_scale=None,max_nfev=400):
    x=np.array(x0,float); s=np.ones_like(x) if x_scale is None else np.array(x_scale,float); r=np.asarray(f(x),float); c=r@r/2; lam=1e-2
    for _ in range(max_nfev):
        J=np.array([(np.asarray(f(x+np.eye(len(x))[i]*s[i]*1e-5))-r)/1e-5 for i in range(len(x))]).T
        A=J.T@J; g=J.T@r; ok=False
        for _ in range(12):
            d=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-12),-g); xn=x+d*s; rn=np.asarray(f(xn),float); cn=rn@rn/2
            if np.isfinite(cn) and cn<c: ok=True; break
            lam*=4
        if not ok: break
        done=(c-cn)<1e-12*c; x,r,c=xn,rn,cn; lam=max(lam/5,1e-12)
        if done: break
    return SimpleNamespace(x=x,fun=r,cost=c)
