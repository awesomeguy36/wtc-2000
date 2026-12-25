import json,glob,sys,math,numpy as np
R=[];nh=0;big=[]
for fn in glob.glob(sys.argv[1]+"/*.json"):
    H="hist" in fn
    for r in json.load(open(fn)):
        g=r.get("g"); 
        if not g: continue
        y=int(r.get("y") or 0); 
        if H and (y>2000 or not (r.get("s") in ("Demolition","Merged","Split","Marked for Demolition") or not r.get("s"))): continue
        for poly in (g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]):
            p=poly[0]; X=(p[0][0]+74.0131)*277400; Y=(p[0][1]-40.7118)*364300; A=abs(sum((a[0]-p[0][0])*(b[1]-p[0][1])-(b[0]-p[0][0])*(a[1]-p[0][1]) for a,b in zip(p,p[1:])))/2*277400*364300
            h=float(r.get("h") or 0); R.append((math.hypot(X,Y),h,A,len(p)-1,H)); 
            if H and h<12 and A>6000 and math.hypot(X,Y)<9000: big.append((round(math.hypot(X,Y)),round(A),r.get("bin"),r.get("name"),r.get("d"),y,round(p[0][1],5),round(p[0][0],5)))
            if H and h<1: nh+=1
R=np.array(R,float); print("n",len(R),"hist",int(R[:,4].sum()),"no height",nh)
for a,b in ((0,3000),(3000,6000),(6000,12000),(12000,25000),(25000,50000),(50000,1e6)):
    q=R[(R[:,0]>=a)&(R[:,0]<b)]; print(a,b,len(q),"verts",int(q[:,3].sum()),">=30ft",int((q[:,1]>=30).sum()),">=45",int((q[:,1]>=45).sum()),">=60",int((q[:,1]>=60).sum()),">=100",int((q[:,1]>=100).sum()),"area>8000",int((q[:,2]>8000).sum()))
print(sorted(big)[:40])
