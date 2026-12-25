"""CC0 scans (ambientCG, tmp/dl/mat) -> game textures. usage: scans.py <source dir>
textures/T_Sc_<name>.png  colour, alpha = roughness; T_Sc_<name>_N.png DirectX normal. T_Fac<i>.png facade colour, alpha 0 glass .5 frame 1 wall; T_Fac<i>_N.png
T_Granite/T_Marble/T_Concrete/T_Asphalt keep their mean colour but now carry the grain of the scans. web/public/tex/{scan_c,scan_n,fac_c,fac_n}.webp: layers one below the other (n: xy normal, z roughness or facade mask); export/scans.json"""
import sys,json,pathlib,numpy as np
from PIL import Image
S=pathlib.Path(sys.argv[1]); D=S/"tmp/dl/mat"; O=S/"textures"; W=S/"web/public/tex"
def pic(n,k,size,mode="RGB"):
    f=[q for q in (D/n).iterdir() if k in q.name][0]; im=Image.open(f); im=im.convert(mode); w,h=im.size
    if w!=h: im=im.crop((0,0,min(w,h),min(w,h)))
    return np.asarray(im.resize((size,size),Image.LANCZOS)).astype(np.float32)/255
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-6,1)**(1/2.4)-.055)
save=lambda f,a,**k:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f,**k)
SC=["Fabric030","Fabric036","Plaster001","Leather026","Wood026","Wood051","Carpet012","Carpet016","Terrazzo005","Metal009","Snow006","Concrete034","Wood058","Footsteps004"]
info={}; C5,N5=[],[]
ONLY=len(sys.argv)>2
for n in SC:
    c=lin(pic(n,"Color",1024)); m=c.mean((0,1)); g=c/np.maximum(m,1e-3)*.25                    # mean 0.25 linear, so the material multiplies by 4 x its own colour
    r=pic(n,"Roughness",1024,"L"); nr=pic(n,"NormalGL",1024); info[n]=dict(i=len(info),mean=[round(float(x),4) for x in m],rough=round(float(r.mean()),3))
    save(O/f"T_Sc_{n}.png",np.dstack([srgb(np.clip(g,0,1)),r])); d=nr.copy(); d[...,1]=1-d[...,1]; save(O/f"T_Sc_{n}_N.png",d)
    q=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS)); C5.append(q(srgb(np.clip(g,0,1)))); N5.append(q(np.dstack([nr[...,:2],r])))
Image.fromarray(np.concatenate(C5)).save(W/"scan_c.webp",quality=90); Image.fromarray(np.concatenate(N5)).save(W/"scan_n.webp",quality=92)
FA=[("Facade018A",6,6),("Facade019A",6,6),("Facade020A",6,6),("Facade021A",16,12),("Facade022A",12,12),("Facade023A",16,8),("Facade024A",8,12),("Facade025A",12,12),("Facade006",14,8),("Facade001",16,10)]; FC,FN=[],[]; fi=[]
for i,(n,nx,ny) in enumerate(FA):
    c=pic(n,"Color",2048); r=pic(n,"Roughness",2048,"L"); me=pic(n,"Metalness",2048,"L"); nr=pic(n,"NormalGL",2048); gl=np.clip((.17-r)/.05,0,1)
    if n in("Facade006","Facade001"): gl=me
    def ph(v,n_): k=len(v)//n_; a_=np.array([v[j::1][:k*n_].reshape(n_,-1).mean(0) if False else 0 for j in (0,)]); q_=np.array([v[(np.arange(n_)*2048/n_+j).astype(int)%2048].mean() for j in range(k)]); lo=np.flatnonzero(q_<=q_.min()+.04); r_=np.split(lo,np.flatnonzero(np.diff(lo)>1)+1); r_=max(r_,key=len); return int(r_.mean())
    ox,oy=ph(gl.mean(0),nx),ph(gl.mean(1),ny); c,r,me,nr,gl=[np.roll(np.roll(q_,-ox,1),-oy,0) for q_ in (c,r,me,nr,gl)]; print(n,ox,oy)
    wall=(1-gl)*(1-np.clip(me*1.2,0,1)); a=.5*(1-gl)+.5*wall; w=wall>.8; m=lin(c)[w].mean(0) if w.any() else np.array([.3,.3,.3]); fi.append(dict(nx=nx,ny=ny,wall=[round(float(x),4) for x in m],glass=round(float(gl.mean()),3)))
    save(O/f"T_Fac{i}.png",np.dstack([c,a])); d=nr.copy(); d[...,1]=1-d[...,1]; save(O/f"T_Fac{i}_N.png",d)
    q=lambda x,s:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).resize((s,s),Image.LANCZOS)); FC.append(q(c,1024)); FN.append(q(np.dstack([nr[...,:2],a]),1024))
Image.fromarray(np.concatenate(FC)).save(W/"fac_c.webp",quality=88); Image.fromarray(np.concatenate(FN)).save(W/"fac_n.webp",quality=88)
# the four stones used by the slab, paving and road materials: same mean as before, real grain
def stone(old,scan,grey,k,nk=1.,size=2048):
    o=np.asarray(Image.open(S/f"backups/tex_v10/T_{old}.png").convert("RGB")).astype(np.float32)/255; mo=lin(o).mean((0,1)); c=lin(pic(scan,"Color",size)); m=c.mean((0,1)); x=c/m
    if grey: x=np.repeat(x.mean(2,keepdims=True),3,2)
    x=1+(x-1)*k; x=np.clip(x,.05,1/mo.max()*.999); save(O/f"T_{old}.png",srgb(x*mo/x.mean()))
    if (S/f"backups/tex_v10/T_{old}_N.png").exists(): d=pic(scan,"NormalGL",size); d[...,1]=1-d[...,1]; d[...,:2]=.5+(d[...,:2]-.5)*nk; save(O/f"T_{old}_N.png",d)
stone("Granite","Granite002A",True,.85); stone("Marble","Marble012",False,.45); stone("Concrete","Concrete034",True,1.); stone("Asphalt","Asphalt012",True,1.)
json.dump(dict(scans=info,fac=fi),open(S/"export/scans.json","w"),indent=1); json.dump(dict(scans=info,fac=fi),open(S/"web/public/scans.json","w")); print(json.dumps(dict(scans=info,fac=fi)))
