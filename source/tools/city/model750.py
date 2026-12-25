"""Table model of Manhattan on floor 107 of 2 WTC: the 750 largest buildings by volume, and the outline of the island -> export/city/model750.json (feet, project axes)"""
import json,numpy as np,cv2,math,sys,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",".."); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo
b=json.load(open(sys.argv[1])); b=b if isinstance(b,list) else b.get("features",b)
def polys(f):
    g=f.get("geometry") or f.get("the_geom"); return [g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]
def name(f): p=f.get("properties",f); return str(p.get("boroname") or p.get("boro_name") or p.get("BoroName"))
P=[p[0] for f in b if name(f)=="Manhattan" for p in polys(f)]; main=max((geo.proj(np.array(p)[:,:2]) for p in P),key=lambda q:cv2.contourArea(q.astype(np.float32)))
out=cv2.approxPolyDP(main.astype(np.float32),160,True)[:,0]
d=np.load(R+"/export/city/buildings.npz"); rows,pts=d["rows"],d["pts"]; L=[]
for r in rows:
    q=pts[int(r[5]):int(r[5]+r[6])]; c=q.mean(0)
    if cv2.pointPolygonTest(main.astype(np.float32),(float(c[0]),float(c[1])),False)<0: continue
    L.append((r[1]*r[3],r[1],q))
L.sort(key=lambda a:-a[0]); bx=[]
for v,h,q in L[:750]:
    (cx,cy),(w,k),a=cv2.minAreaRect(q.astype(np.float32)); bx.append([round(float(t),1) for t in (cx,cy,w,k,a,h)])
json.dump(dict(land=np.round(out,0).tolist(),box=bx),open(R+"/export/city/model750.json","w")); print(len(out),"outline points",len(bx),"buildings, from",len(L),"extent",out.min(0),out.max(0))
