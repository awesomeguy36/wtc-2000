"""Rectify the 1976 overhead plaza photo (study only) to a plan view, using known tower corners and the round basin."""
import sys,numpy as np,cv2
from numpy.linalg import lstsq
sys.path.insert(0,sys.argv[2]); import layout as L
im=cv2.imread(sys.argv[1]); s=im.shape[1]/1500
W=L.T_REF/2-L.T_CHAMFER; X=L.T_REF/2
P=[((645,320),(L.T2[0]+W,L.T2[1]+X)),((1098,320),(L.T2[0]-W,L.T2[1]+X)),((1340,466),(L.T1[0]+X,L.T1[1]-W))]
rim=[(387,690),(793,688),(590,841),(600,553),(445,797),(735,797),(445,593),(745,592)]   # basin edge
ring=[(262,690),(938,690),(600,975),(610,490)]                                           # outer edge of planter ring
def H(p): return np.append(p,1).reshape(3,3)
def ap(h,q): v=h@np.array([*q,1.]); return v[:2]/v[2]
def res(p):
    h=H(p[:8]); c=p[8:10]; r=[]
    for a,b in P: r+=list((ap(h,a)-b)*1.)
    for q in rim: r.append(np.hypot(*(ap(h,q)-c))-p[10])
    for q in ring: r.append(np.hypot(*(ap(h,q)-c))-p[11])
    r+=list((c-np.array(L.FOUNTAIN))*.3); return np.array(r)
# start: affine-ish guess from 4 points
src=np.float32([a for a,_ in P]+[(590,690)]); dst=np.float32([b for _,b in P]+[L.FOUNTAIN]); h0=cv2.getPerspectiveTransform(src,dst); h0/=h0[2,2]
p=np.concatenate([h0.ravel()[:8],L.FOUNTAIN,[42,69]]); lam=1e-3; sc=np.maximum(abs(p),1e-7)
for it in range(400):
    r=res(p); J=np.array([(res(p+np.eye(len(p))[i]*sc[i]*1e-6)-r)/1e-6 for i in range(len(p))]).T
    d=np.linalg.solve(J.T@J+lam*np.eye(len(p)),-J.T@r)*sc
    if (res(p+d)**2).sum()<(r**2).sum(): p=p+d; lam*=.5
    else: lam*=3
    if lam>1e12: break
r=res(p); h=H(p[:8]); print("rms ft",np.sqrt((r**2).mean()).round(2),"centre",p[8:10].round(1),"basin R",p[10].round(1),"ring R",p[11].round(1)); print("residuals",r.round(1))
pts=dict(ring_inner=[(300,745),(905,745)],lampA=(143,720),lampB=(307,543),lampC=(507,468),lampD=(716,468),lampE=(905,530),lampF=(1048,690),lampG=(1003,966),lampH=(172,1000),pl=[(188,684),(228,706),(176,739),(204,924),(277,914),(255,984)],ideogram=[(1062,383),(1116,412)])
for k,v in pts.items():
    for q in (v if isinstance(v,list) else [v]):
        w=ap(h,q); d=w-p[8:10]; print(k,q,"->",w.round(0),"r",np.hypot(*d).round(1),"ang",np.degrees(np.arctan2(d[1],d[0])).round(1))
S=4; x0,y0=60,20; M=np.array([[S,0,-x0*S],[0,-S,320*S],[0,0,1.]])@h@np.diag([1/s,1/s,1]); cv2.imwrite(sys.argv[3],cv2.warpPerspective(im,M,(300*S,300*S)))
