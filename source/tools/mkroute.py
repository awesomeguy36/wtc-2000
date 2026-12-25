"""Camera route from project feet (w) or hotel room feet (r): mkroute.py out.csv name w|r x y z tx ty tz hour ..."""
import sys,math; sys.path.insert(0,"."); import layout as L
W0,W1=L.WTC3[5],L.WTC3[4]; hl=math.dist(W0,W1); hu=((W1[0]-W0[0])/hl,(W1[1]-W0[1])/hl)
hw=lambda s,t:(W0[0]+hu[0]*(s+L.HOTEL_IN)-hu[1]*t,W0[1]+hu[1]*(s+L.HOTEL_IN)+hu[0]*t)
a=sys.argv[2:]; o=[]
for i in range(0,len(a),9):
    n,f=a[i:i+2]; v=[float(q) for q in a[i+2:i+9]]; p,t=v[:3],v[3:6]
    if f=="r": p=[*hw(*p[:2]),p[2]]; t=[*hw(*t[:2]),t[2]]
    d=[t[k]-p[k] for k in range(3)]; o.append(f"{n},fly,{p[0]*30.48:.0f},{-p[1]*30.48:.0f},{p[2]*30.48:.0f},{math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))):.1f},{math.degrees(math.atan2(-d[1],d[0])):.1f},{v[6]:g}")
open(sys.argv[1],"w",newline="\n").write("\n".join(o)+"\n"); print(*o,sep="\n")
