"""Fit: city map (feet, true north) -> project grid, from building outlines on the FEMA site map that also exist in the city data."""
import json,sys,glob,math,numpy as np
sys.path.insert(0,sys.argv[2]); import layout as L
LAT0,LON0=40.7118,-74.0131; KY=364567.2*(1); a=6378137.; f=1/298.257223563; e2=f*(2-f); s=math.sin(math.radians(LAT0)); M=a*(1-e2)/(1-e2*s*s)**1.5; N=a/math.sqrt(1-e2*s*s); KY=math.radians(1)*M/.3048; KX=math.radians(1)*N*math.cos(math.radians(LAT0))/.3048
def en(p): return ((p[0]-LON0)*KX,(p[1]-LAT0)*KY)
def ac(p):
    A=cx=cy=0
    for (x0,y0),(x1,y1) in zip(p,p[1:]+p[:1]): c=x0*y1-x1*y0; A+=c; cx+=(x0+x1)*c; cy+=(y0+y1)*c
    return (abs(A)/2,cx/(3*A),cy/(3*A)) if abs(A)>1 else (0,0,0)
C=[]
for fn in glob.glob(sys.argv[1]+"/*.json"):
    for r in json.load(open(fn)):
        g=r.get("g"); 
        if not g: continue
        p0=g["coordinates"][0][0][0] if g["type"]=="MultiPolygon" else g["coordinates"][0][0]
        if abs(p0[0]-LON0)>.012 or abs(p0[1]-LAT0)>.009: continue
        for poly in (g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]):
            q=[en(p) for p in poly[0][:-1]]; A,x,y=ac(q)
            if A>4000: C.append((A,x,y,r.get("bin"),q))
print("city",len(C)); T=[]
for p in json.load(open(sys.argv[3]))["tan"]:
    A,x,y=ac([L.m(*q) for q in p]); 
    if A>6000: T.append((A,x,y))
print("map",len(T)); best=None
def tr(P,x,y): c,s=math.cos(P[0]),math.sin(P[0]); return P[3]*(c*x-s*y)+P[1],P[3]*(s*x+c*y)+P[2]
def pairs(P,r):
    o=[]
    for A,x,y in T:
        k=min(C,key=lambda c:math.dist(tr(P,c[1],c[2]),(x,y))+200*abs(math.log(c[0]/A))); 
        if math.dist(tr(P,k[1],k[2]),(x,y))<r and abs(math.log(k[0]/A))<.18: o.append((k,(x,y),A))
    return o
for th in (27,29,31):
    P=[math.radians(th),0,0,1]
    for r in (300,200,120,70,40,30,30,30):
        o=pairs(P,r)
        if len(o)<4: break
        X=np.array([(k[1],k[2]) for k,_,_ in o]); Y=np.array([y for _,y,_ in o]); mx,my=X.mean(0),Y.mean(0); U=X-mx; V=Y-my; H=(U*V).sum(); K=(U[:,0]*V[:,1]-U[:,1]*V[:,0]).sum(); t=math.atan2(K,H); sc=math.hypot(H,K)/(U**2).sum(); c,s=math.cos(t),math.sin(t); P=[t,my[0]-sc*(c*mx[0]-s*mx[1]),my[1]-sc*(s*mx[0]+c*mx[1]),sc]
    o=pairs(P,30); e=[math.dist(tr(P,k[1],k[2]),y) for k,y,_ in o]; print(th,"theta",round(math.degrees(P[0]),3),"shift",round(P[1],1),round(P[2],1),"scale",round(P[3],4),"n",len(o),"rms",round(float(np.sqrt(np.mean(np.square(e)))),1)); print([(k[3],round(z)) for (k,_,_),z in zip(o,e)])
