# Pieces from WTC Helper's packs, noted while a room is built and placed in rooms.py
import math, json
_hq=HQSRC+"/meshes.json"; HQI=json.load(open(_hq)) if os.path.exists(_hq) else {}; HQD={n:HQSRC for n in HQI}; _hb=HQSRC+"b"; HQI.update({n:i for n,i in (json.load(open(_hb+"/meshes.json")) if os.path.exists(_hb+"/meshes.json") else {}).items() if n not in HQI}); [HQD.setdefault(n,_hb) for n in HQI]; HQM={}; HQB=[]; RH=random.Random(2000)
def hq(n,x,y,z,yaw,nc=False):                                # a modelled piece from WTC Helper's second pack, noted here and placed in rooms.py; False when the pack is missing
    if "SM_HQ_"+n not in HQI: return False
    HQB.append(("SM_HQ_"+n,x,y,z,yaw%360,nc)); return True
_NEW={i["replaces"]:n for n,i in HQI.items() if i.get("replaces")}
def hp(n,x,y,z,yaw,nc=False): HQB.append((_NEW.get("SM_HP_"+n,"SM_HP_"+n),x,y,z,yaw%360,nc))        # a piece of the first pack
def hqout(n): HQM[n]=HQB[:]; HQB.clear()
def loc(x,y,yaw,u,v): c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return x+u*c-v*s,y+u*s+v*c
