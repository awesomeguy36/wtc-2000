"""Test routes for the rooms of 4, 5 and 6 WTC from WTC Helper's own camera and walk lists -> tour_rv.csv, tour_rw4/5/6.csv, web/public/roomwalks.json"""
import json,math
H="../helper/ready/wtc%s-v2/"; o=[]; W={}
for w in "456":
    for c in json.load(open(H%w+"cameras.json")):
        p=(c["x"],c["y"],c["z"]); d=[c["look"][k]-p[k] for k in range(3)]; o.append(f"r{w}_{c['name']},fly,{p[0]*100:.0f},{-p[1]*100:.0f},{p[2]*100:.0f},{math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))):.1f},{math.degrees(math.atan2(-d[1],d[0])):.1f},11")
    L=json.load(open(H%w+"walks.json")); W[w]=L
    open(f"unreal/scripts/tour_rw{w}.csv","w",newline="\n").write("".join(f"w{w}_{i:02d},walk,{q['x']*100:.0f},{-q['y']*100:.0f},{q['z']*100+95:.0f},0,{-q['yaw']:.1f},11\n" for i,q in enumerate(L)))
open("unreal/scripts/tour_rv.csv","w",newline="\n").write("\n".join(o)+"\n"); json.dump(W,open("web/public/roomwalks.json","w")); print(len(o),{k:len(v) for k,v in W.items()})
