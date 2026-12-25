"""City around the WTC, about 2000. Reads NYC Open Data outlines (current + demolished since 2001), USGS terrain, borough/county outlines, parks, NJ roads; writes export/city/*.
Rules: keep buildings finished by 2000 or unknown; add those demolished in 2001 or later; never invent a height without marking it (count is printed)."""
import os,json,glob,sys,math,struct,zipfile,time,random,numpy as np,cv2
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))).replace(chr(92),'/')+"/source"; sys.path.insert(0,S); import layout as L
D=S+"/../reference/nyc"; OUT=S+"/export/city"; T0=time.time(); rnd=random.Random(7)
TH,SX,SY,SC=math.radians(30.537),-34.6,72.4,1.0231          # tools/city/register.py: 25 buildings, rms 3.7 ft
LAT0,LON0=40.7118,-74.0131; a_=6378137.; e2=(1/298.257223563)*(2-1/298.257223563); s_=math.sin(math.radians(LAT0)); KY=math.radians(1)*a_*(1-e2)/(1-e2*s_*s_)**1.5/.3048; KX=math.radians(1)*a_/math.sqrt(1-e2*s_*s_)*math.cos(math.radians(LAT0))/.3048
C,Sn=math.cos(TH),math.sin(TH); ZREF=11.55                   # street level (Port Authority 310) in feet above sea level: 310 - 297.35 - 1.1 (NGVD29 to NAVD88)
def proj(ll):                                               # lon/lat array -> project feet. True scale; the traced site map runs 2.3% large, so its surroundings are moved out by at most 28 ft
    ll=np.asarray(ll,float); x=(ll[...,0]-LON0)*KX; y=(ll[...,1]-LAT0)*KY; X=C*x-Sn*y+SX/SC; Y=Sn*x+C*y+SY/SC; r=np.hypot(X,Y); k=1+.0231*np.minimum(1,1200/np.maximum(r,1)); return np.stack([X*k,Y*k],-1)
def inv(X,Y): x=X-SX/SC; y=Y-SY/SC; return LON0+(C*x+Sn*y)/KX,LAT0+(-Sn*x+C*y)/KY
def area(p): x,y=p[:,0],p[:,1]; return .5*float(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))
def polys(g): return (g["coordinates"] if g["type"]=="MultiPolygon" else [g["coordinates"]]) if g else []
def inside(p,poly):
    c=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: c=not c
    return c
SITE=L.SITE; W7=[(x,y) for x,y in L.WTC7]; WFC=[L.m(*p) for p in ((300,420),(215,560),(380,800),(90,420))]
FIX={"1001059":517.}                                        # Deutsche Bank / Bankers Trust: the file holds its half-demolished height
def rtif(n):
    from PIL import Image; return np.asarray(Image.open(D+"/"+n+".tif"))
def load(fn):
    out=[]; H="hist" in fn
    for r in json.load(open(fn)):
        y=int(r.get("y") or 0)
        if H and (y>2000 or r.get("s") not in ("Demolition","Merged","Split","Marked for Demolition",None)): continue
        h=float(r.get("h") or 0); e=float(r.get("e") or -99); h=FIX.get(r.get("bin"),h)
        for poly in polys(r.get("g")):
            p=proj(poly[0][:-1]); A=area(p)
            if abs(A)<150 or len(p)<3: continue
            p=p if A>0 else p[::-1]; A=abs(A); c=p.mean(0); d=float(np.hypot(*c)); hh=h; est=0
            if d<2600:
                if inside(c,SITE) or inside(c,W7) or (not H and y==0): continue
                if min(math.dist(c,w) for w in WFC)<430 and c[0]<-330 and A>30000: continue        # World Financial Center: built separately
            if hh<9: hh=(25 if A<2500 else 45 if A<9000 else 60) if hh<1 or H else hh; est=1
            out.append((d,hh,e,A,y,p,est))
    return out
def main():
    global B
    from multiprocessing import Pool; import pickle
    pk=OUT+"/cache.pkl"
    if os.path.exists(pk) and os.path.getmtime(pk)>os.path.getmtime(D+"/raw/hist_0.json") and "--fresh" not in sys.argv: B=pickle.load(open(pk,"rb"))
    else:
        with Pool(5) as P: B=[b for q in P.map(load,sorted(glob.glob(D+"/raw/*.json"))) for b in q]
        pickle.dump(B,open(pk,"wb"),4)
    print("buildings",len(B),"height guessed",sum(b[6] for b in B),round(time.time()-T0),"s",flush=True); work()
def work():
    # ---- terrain
    dn=rtif("dem_near").astype(np.float32); df=rtif("dem_far").astype(np.float32); bn=(-74.075,40.665,-73.95,40.76); bf=(-74.52,40.35,-73.52,41.08)
    def dem(X,Y):
        lo,la=inv(X,Y)
        def smp(im,b): h,w=im.shape; return cv2.remap(np.nan_to_num(im,nan=0),((lo-b[0])/(b[2]-b[0])*w-.5).astype(np.float32),((b[3]-la)/(b[3]-b[1])*h-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        z=smp(df,bf); m=(lo>bn[0]+.002)&(lo<bn[2]-.002)&(la>bn[1]+.002)&(la<bn[3]-.002); z=np.where(m,smp(dn,bn),z); return np.where(np.abs(z)<2000,z,0)/.3048
    # ---- outlines
    boro=[(r["boroname"],[proj(p[0]) for p in polys(r["the_geom"])]) for r in json.load(open(D+"/b1.json"))]
    def shp(zf,name):
        z=zipfile.ZipFile(zf); b=z.read(name+".shp"); f=z.read(name+".dbf"); n,hl,rl=struct.unpack("<IHH",f[4:12]); fl=[]; o=32
        while f[o]!=13: fl.append((f[o:o+11].split(b"\0")[0].decode(),f[o+16])); o+=32
        i=100; k=0
        while i<len(b):
            ln=struct.unpack(">i",b[i+4:i+8])[0]*2; q=b[i+8:i+8+ln]; rec=f[hl+k*rl+1:hl+(k+1)*rl]; at={}; o=0
            for nm,w in fl: at[nm]=rec[o:o+w].decode("latin1").strip(); o+=w
            if struct.unpack("<i",q[:4])[0] in (3,5):
                np_,nt=struct.unpack("<ii",q[36:44]); parts=list(struct.unpack(f"<{np_}i",q[44:44+4*np_]))+[nt]; pt=np.frombuffer(q[44+4*np_:44+4*np_+16*nt],"<f8").reshape(-1,2); yield at,[pt[x:y] for x,y in zip(parts,parts[1:])]
            i+=8+ln; k+=1
    cnt=[]
    for at,ps in shp(D+"/census/county.zip","cb_2020_us_county_500k"):
        if at["STATEFP"] in ("34","36","09") and at["GEOID"] not in ("36061","36047","36081","36005","36085"):
            ps=[p for p in ps if p[:,0].max()>-74.7 and p[:,0].min()<-73.3 and p[:,1].max()>40.2 and p[:,1].min()<41.2]
            cnt+=[proj(p) for p in ps]
    parks=[proj(p[0]) for r in json.load(open(D+"/parks.json")) for p in polys(r.get("g"))]
    roads=[proj(p) for at,ps in shp(D+"/census/roads_hudson.zip","tl_2020_34017_roads") for p in ps]
    print("outlines",len(cnt),"parks",len(parks),"nj roads",len(roads),round(time.time()-T0),"s")
    # ---- ground pictures: colour, alpha = water
    PAL=np.array([(88,84,80),(112,106,98),(70,68,68),(128,122,114),(96,80,70),(60,58,60),(140,136,130)],np.uint8)   # roofs: tar, gravel, silver, brick dust
    def ground(name,half,n,ss,minA):
        if os.path.exists(f"{OUT}/{name}.png") and "--ground" not in sys.argv and "--fresh" not in sys.argv: return cv2.imread(f"{OUT}/{name}.png",cv2.IMREAD_UNCHANGED)[...,3]
        N=n*ss; f=N/(2*half); q=lambda p:np.round(np.stack([(p[:,0]+half)*f,(half-p[:,1])*f],-1)*16).astype(np.int32)
        g=(np.arange(N,dtype=np.float32)+.5)/f-half; land=np.zeros((N,N),np.uint8); nyc=np.zeros((N,N),np.uint8)
        for p in cnt: cv2.fillPoly(land,[q(p)],255,cv2.LINE_8,4)
        for _,ps in boro: 
            for p in ps: cv2.fillPoly(nyc,[q(p)],255,cv2.LINE_8,4)
        step=max(1,int(round(32 if half<5e4 else 8))); gx,gy=np.meshgrid(g[::step],-g[::step]); el=cv2.resize(dem(gx,gy).astype(np.float32),(N,N),interpolation=cv2.INTER_LINEAR)
        if half<5e4:                                            # New Jersey side near by: the shore from the terrain itself, sharper than the county outline
            gx2,gy2=np.meshgrid(g[::4],-g[::4]); lo,_=inv(gx2,gy2); e4=dem(gx2,gy2).astype(np.float32); wet=(e4<2.6).astype(np.uint8)*255; wet=cv2.morphologyEx(wet,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); land[cv2.resize(wet,(N,N),interpolation=cv2.INTER_LINEAR)>127]=0
        land=cv2.bitwise_or(land,nyc); rng=np.random.default_rng(5)
        img=np.empty((N,N,3),np.uint8); img[:]=(104,102,98)
        bl=np.zeros((N,N),np.uint8); order=sorted((b for b in B if b[3]>=minA and abs(b[5][0][0])<half and abs(b[5][0][1])<half),key=lambda b:b[1])
        for b in order: cv2.fillPoly(bl,[q(b[5])],255,cv2.LINE_8,4)
        dens=cv2.GaussianBlur(cv2.resize(bl,(N//8,N//8),interpolation=cv2.INTER_AREA),(0,0),max(2,220*f/8)).astype(np.float32)/255; dens=cv2.resize(dens,(N,N)); gr=np.clip((.30-dens)/.26,0,1)[...,None]
        grass=np.array((92,99,70),np.float32); nj=((land>0)&(nyc==0))
        noise=cv2.resize(rng.normal(0,1,(N//ss//4,N//ss//4)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
        img=(img*(1-gr*.8)+grass*gr*.8); img=np.where(nj[...,None],img*.55+np.array((100,98,86))*.45+noise[...,None]*7,img+noise[...,None]*3).clip(0,255).astype(np.uint8); del gr,dens
        if half<5e4:                                            # small blocks on the New Jersey side, texture only
            jn=np.zeros((N,N),np.uint8)
            for p in roads: cv2.polylines(jn,[q(p)],False,255,max(1,int(34*f)),cv2.LINE_AA,4)
            spk=cv2.resize(rng.integers(0,255,(int(2*half/38),int(2*half/55)),np.uint8),(N,N),interpolation=cv2.INTER_NEAREST); m=nj&(jn<128)&(spk>120); img[m]=(img[m]*.35+np.stack([spk*.32+52]*3,-1)[m]*.65).astype(np.uint8); m=nj&(jn>=128); img[m]=(112,110,106)
        pk=np.zeros((N,N),np.uint8)
        for p in parks: cv2.fillPoly(pk,[q(p)],255,cv2.LINE_8,4)
        m=pk>0; img[m]=np.clip(np.array((64,76,50))+noise[m][:,None]*7,0,255).astype(np.uint8)
        for b in order: c=PAL[int(b[3]*7+b[1])%7]; cv2.fillPoly(img,[q(b[5])],tuple(int(v) for v in c),cv2.LINE_8,4)
        img[land==0]=(30,44,48); al=255-land
        img=cv2.resize(img,(n,n),interpolation=cv2.INTER_AREA); al=cv2.resize(al,(n,n),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f"{OUT}/{name}.png",np.dstack([img[...,::-1],al])); print(name,round(time.time()-T0),"s"); return al
    aN=ground("T_CityGroundNear",16384.,4096,1,150); aF=ground("T_CityGroundFar",131072.,4096,2,350)
    # ---- height grids (feet above the lobby street level); water flat
    def grid(half,n,al):
        g=np.linspace(-half,half,n); X,Y=np.meshgrid(g,g); z=dem(X,Y)-ZREF; k=cv2.GaussianBlur(al,(0,0),1.2); w=cv2.remap(k,((X+half)/(2*half)*al.shape[1]-.5).astype(np.float32),((half-Y)/(2*half)*al.shape[0]-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return np.where(w>110,-ZREF-1,np.maximum(z,-ZREF+1.5)).astype(np.float32)
    zN=grid(16384.,257,aN); zF=grid(131072.,257,aF)
    np.savez(OUT+"/terrain.npz",near=zN,far=zF)
    # ---- buildings to model
    keep=[b for b in B if b[0]<12000 or (b[0]<25000 and (b[1]>=45 or b[3]>8000)) or (b[0]<50000 and (b[1]>=48 or b[3]>10000)) or b[1]>=70 or b[3]>30000]
    def pack(b):
        d,h,e,A,y,p,est=b; full=d<2600 or (d<12000 and (h>=45 or A>8000)) or h>=150
        if not full or len(p)==4:
            (cx,cy),(w,hh),an=cv2.minAreaRect(p.astype(np.float32)); k=min(1.,math.sqrt(A/max(w*hh,1))); an=math.radians(an); ux,uy=math.cos(an),math.sin(an); w*=k/2; hh*=k/2; q=np.array([(cx+ux*x-uy*z,cy+uy*x+ux*z) for x,z in ((-w,-hh),(w,-hh),(w,hh),(-w,hh))])
            q=q if area(q)>0 else q[::-1]
            if not full: p=q
        return p
    rows=[]; pts=[]; o=0
    gx=np.array([b[5].mean(0) for b in keep]); pad=-len(gx)%256; G=np.vstack([gx,np.zeros((pad,2))]).reshape(-1,256,2); el=dem(G[...,0],G[...,1]).ravel()[:len(gx)]
    for b,z in zip(keep,el):
        p=pack(b); g=b[2] if b[2]>-90 else z; rows.append((b[0],b[1],g-ZREF,b[3],b[4],o,len(p),b[6])); pts.append(p); o+=len(p)
    np.savez(OUT+"/buildings.npz",rows=np.array(rows,np.float64),pts=np.vstack(pts)); print("modelled",len(rows),"points",o,"tris about",sum(3*int(r[6])-2 for r in rows),round(time.time()-T0),"s")

if __name__=='__main__': main()
