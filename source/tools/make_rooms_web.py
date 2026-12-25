"""Pictures and materials of WTC Helper's packs, made small for the browser: web/public/rooms. Run: python make_rooms_web.py <source dir>"""
import cv2,json,os,sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(sys.argv[1]); H="../helper/ready"; O="web/public/rooms"; os.makedirs(O,exist_ok=True); M={}; fs={}
for d in ("common-v1","common-v2","common-v2b","stage-v2","wtc4-v2","wtc5-v2","wtc6-v2","../../source/own-v1"):
    H=os.environ["WTC_HQ"]+"/.." if d=="common-v2" and os.environ.get("WTC_HQ") else "../helper/ready"; d=os.path.basename(os.environ["WTC_HQ"]) if H!="../helper/ready" else d; p=f"{H}/{d}/materials.json"
    if not os.path.exists(p): continue
    for n,v in json.load(open(p)).items():
        M[n]=v
        for k in ("color","normal_gl","roughness","metallic_map"):
            if isinstance(v.get(k),str): f=f"{H}/{d}/{v[k]}"; f=f if os.path.exists(f) else f[:-4]+".png"; fs[f]=k
def one(a):
    f,k=a; o=f"{O}/{os.path.splitext(os.path.basename(f))[0]}.webp"
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f): return os.path.getsize(o)
    im=cv2.imread(f); h,w=im.shape[:2]; b=os.path.basename(f); lim=1024 if b.startswith(("T_G_","T_G2_","T_HQ_","T_HR_","T_ST_")) and k in("color","normal_gl") else 512; q=min(1,lim/max(h,w)); im=cv2.resize(im,(int(w*q),int(h*q)),interpolation=cv2.INTER_AREA) if q<1 else im; cv2.imwrite(o,im,[cv2.IMWRITE_WEBP_QUALITY,82]); return os.path.getsize(o)
with ThreadPoolExecutor(6) as e: n=sum(e.map(one,fs.items()))
json.dump(M,open(O+"/materials.json","w")); print(len(M),"materials",len(fs),"pictures",n//1024,"KB")
