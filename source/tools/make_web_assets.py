"""Browser textures, character thumbnails and original sounds. usage: make_web_assets.py <source dir>. Sounds are synthesised here, no recordings."""
import sys,cv2,numpy as np,pathlib,wave
S=pathlib.Path(sys.argv[1]); O=S/"web/public"; (O/"tex").mkdir(parents=True,exist_ok=True); (O/"img").mkdir(exist_ok=True); (O/"snd").mkdir(exist_ok=True)
rd=lambda n,f=cv2.IMREAD_COLOR:cv2.imread(str(S/f"textures/T_{n}.png"),f); W=lambda n,i,q=88:cv2.imwrite(str(O/f"tex/{n}.webp"),i,[cv2.IMWRITE_WEBP_QUALITY,q])
for n in("Metal","Granite","Grunge","Marble","Concrete","Asphalt"): W(n,cv2.resize(rd(n),(1024,1024),interpolation=cv2.INTER_AREA))
W("Water",cv2.resize(rd("Water_N"),(512,512),interpolation=cv2.INTER_AREA))
for a,b in(("LeafA","Leaf"),("BlossomA","Blossom")):
    c=rd(b); m=rd(b+"_M")[...,0]; k=512 if b=="Leaf" else 128; W(a,cv2.resize(np.dstack([c,m]),(k,k),interpolation=cv2.INTER_AREA),92)
P=S.parent/"reference/rocketbox/previews"
for i,n in enumerate("Business_Male_01 Business_Male_02 Business_Male_03 Business_Male_05 Business_Female_01 Business_Female_02 Business_Female_03 Business_Female_04".split()):
    f=next(P.glob(n+".*")); im=cv2.imread(str(f),cv2.IMREAD_UNCHANGED); im=(im//257).astype(np.uint8) if im.dtype==np.uint16 else im; h,w=im.shape[:2]
    a=im[...,3]>20 if im.shape[2]==4 else im.max(2)>12; ys,xs=np.where(a); y0=ys.min(); top=xs[ys<y0+(ys.max()-y0)*.1]; cx=int(top.mean()); s=int((ys.max()-y0)*.36); b=im[...,:3].astype(np.float32); al=(im[...,3:]/255. if im.shape[2]==4 else a[...,None].astype(np.float32)); b=b*al+np.array([62,56,52])*(1-al)
    q=cv2.copyMakeBorder(b,s,s,s,s,cv2.BORDER_REPLICATE)[y0+s-int(s*.08):y0+s-int(s*.08)+s,cx+s-s//2:cx+s-s//2+s]; cv2.imwrite(str(O/f"img/{n}.webp"),cv2.resize(q,(256,256),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
SR=22050; R=np.random.default_rng(4)
def save(n,x,peak=.8):
    x=x/np.abs(x).max()*peak; f=wave.open(str(O/f"snd/{n}.wav"),"wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes()); f.close()
def band(n,lo,hi,tilt=1.):                                  # noise shaped in the frequency domain, so it loops without a seam
    k=np.fft.rfftfreq(n,1/SR); A=np.where((k>lo)&(k<hi),1/np.maximum(k,20)**(tilt/2),0); return np.fft.irfft(A*np.exp(2j*np.pi*R.random(len(k))),n)
n=SR*8; w=band(n,180,9000,.9); m=1+.18*band(n,.3,6,0)/np.abs(band(n,.3,6,0)).max(); save("fountain",w*m)
n=SR*16; c=band(n,35,420,2.4); c/=c.std(); d=band(n,300,1800,1.6); d/=d.std(); save("city",c+.12*d,.7)
# an original slow piano piece in C, 4/4, so the plaza speakers have something of ours to play until a song is added
bpm=72; beat=60/bpm; L=int(SR*beat*32); y=np.zeros(L+SR*4)
def note(t,mi,v,dur):
    f=440*2**((mi-69)/12); T=np.arange(int(SR*min(dur+1.6,4)))/SR; s=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*T)*a*np.exp(-T*(.9+.55*h)) for h,a in enumerate((1,.55,.28,.16,.09,.05),1) if f*h<SR/2); s*=np.minimum(1,T/.004)*np.clip((dur+1.6-T)/.8,0,1); i=int(t*beat*SR); y[i:i+len(s)]+=s*v
CH=[(48,[64,67,71]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67]),(40,[59,64,67]),(45,[60,64,67]),(50,[60,65,69]),(43,[59,65,67])]; ME=[(0,79,1.5),(1.5,76,.5),(2,74,2),(4,72,1),(5,76,1),(6,81,2),(8,77,1.5),(9.5,76,.5),(10,72,2),(12,74,3),(16,79,1),(17,83,1),(18,81,2),(20,79,1.5),(21.5,76,.5),(22,72,2),(24,74,1),(25,77,1),(26,76,1),(27,72,1),(28,74,3.5)]
for b,(ba,ch) in enumerate(CH):
    note(b*4,ba,.5,3.5); note(b*4+2,ba+7,.28,1.8)
    for i,m_ in enumerate(ch): note(b*4+.5+i*.5,m_,.2,2); note(b*4+2.5+i*.5,m_,.17,1.4)
for t,m_,d_ in ME: note(t,m_,.5,d_)
y[:SR*4]+=y[L:L+SR*4]; y=y[:L]; z=y.copy()
for d_,g in((.031,.3),(.047,.24),(.083,.18),(.127,.12)): z+=np.roll(y,int(d_*SR))*g
save("plaza_theme",z)
print("RESULT",sum(f.stat().st_size for f in O.rglob("*") if f.is_file())//1024,"KB in public")
