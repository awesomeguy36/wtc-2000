"""Our own small pack for office walls: framed prints made from our own renders, a wall map from the city data, whiteboard, notice board. python own_pack.py <source dir>  -> own-v1/"""
import cv2,json,os,sys,random,math
import numpy as np
os.chdir(sys.argv[1]); O="own-v1"; os.makedirs(O+"/textures",exist_ok=True); M={}; R=random.Random(7)
def save(n,im,**k): cv2.imwrite(f"{O}/textures/T_G_{n}.jpg",im,[cv2.IMWRITE_JPEG_QUALITY,92]); M["G_"+n]=dict(color=f"textures/T_G_{n}.jpg",uv="0..1",emissive=0,metallic=0,**{"roughness_factor":.3,**k})
def mat_(im,w=1024,h=768,m=.12):                           # white mount with a bevel round the picture
    a=np.full((h,w,3),(232,238,240),np.uint8); p=int(h*m); W,H=w-2*p,h-2*p-int(h*.03); s=max(W/im.shape[1],H/im.shape[0]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); y,x=(im.shape[0]-H)//2,(im.shape[1]-W)//2; a[p:p+H,p:p+W]=im[y:y+H,x:x+W]
    cv2.rectangle(a,(p-5,p-5),(p+W+4,p+H+4),(205,212,216),3); return a
def bw(im,warm=.0):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; lo,hi=np.percentile(g,(1,99)); g=np.clip((g-lo)/(hi-lo),0,1); g=g*g*(3-2*g); return (np.stack([g*(1-warm),g*(1-warm*.4),g],2)*235+10).astype(np.uint8)
S="../docs/shots/"
for i,(f,k) in enumerate((("v0.3/04_look_up",0.),("v0.3/05_wtc2",.12),("v0.3/23_south_street",0.),("v0.3/25_skin_high",.1),("v1.0/d_win",None),("v0.5/s_aerial",None))):
    im=cv2.imread(S+f+".png"); im=im[:int(im.shape[0]*.9)] ; save(f"OwnPrint{i}",mat_(im if k is None else bw(im,k)))
c=cv2.imread("export/city/T_CityGroundFar.png"); n=c.shape[0]; q=c[int(n*.30):int(n*.70),int(n*.30):int(n*.70)]; q=cv2.resize(q,(1024,1024),interpolation=cv2.INTER_AREA); q=(255*np.clip((q/255.)**.62*1.12,0,1)).astype(np.uint8); save("OwnMap",mat_(q,1024,1024,.05))
w=np.full((768,1024,3),(246,248,247),np.float32)          # whiteboard: half wiped notes
n_=cv2.resize(np.random.default_rng(3).random((12,16)).astype(np.float32),(1024,768),interpolation=cv2.INTER_CUBIC); w-=n_[...,None]*9; w=w.astype(np.uint8).copy()
ink=[(120,60,30),(40,40,190),(60,110,40),(40,40,40)]
def scrib(x,y,l,h,c,t=2):
    P=[]; u=0
    while u<l: u+=h*.32; P.append((int(x+u+R.uniform(-.1,.1)*h),int(y+R.uniform(-.5,.5)*h)))
    cv2.polylines(w,[np.array(P)],False,c,t,cv2.LINE_AA)
for k in range(9): x=70; y=90+k*52; [scrib(x+sum(L[:j])+22*j,y,L[j],22,ink[0]) for L in [[R.randint(40,120) for _ in range(3)]] for j in range(3)]
cv2.arrowedLine(w,(560,430),(960,430),ink[3],3,cv2.LINE_AA,tipLength=.03); cv2.arrowedLine(w,(560,430),(560,110),ink[3],3,cv2.LINE_AA,tipLength=.04); cv2.polylines(w,[np.array([(560+int(38*i),int(400-22*i-28*math.sin(i*1.1))) for i in range(10)])],False,ink[1],4,cv2.LINE_AA)
for i in range(3): cv2.rectangle(w,(580+130*i,540),(680+130*i,610),ink[2],3,cv2.LINE_AA); scrib(592+130*i,575,70,18,ink[0])
[cv2.arrowedLine(w,(680+130*i,575),(708+130*i,575),ink[3],3,cv2.LINE_AA,tipLength=.3) for i in range(2)]; save("OwnWhiteboard",w,roughness_factor=.16)
r=np.random.default_rng(5); g=cv2.GaussianBlur(r.random((768,1024)).astype(np.float32),(0,0),1.6); g=(g-g.min())/(g.max()-g.min()); b=np.stack([70+55*g,120+70*g,165+70*g],2).astype(np.uint8)   # cork with sheets
for i in range(13):
    ww,hh=R.choice(((130,168),(130,168),(168,130),(90,90))); x,y=R.randint(30,1024-ww-30),R.randint(30,768-hh-30); a=np.full((hh,ww,3),R.choice(((244,246,246),(244,246,246),(170,236,250),(238,226,196))),np.uint8)
    for j in range(3,hh//11-2): cv2.line(a,(12,j*11),(ww-14-R.randint(0,ww//3),j*11),(120,120,120),2 if j==3 else 1)
    m=cv2.getRotationMatrix2D((ww/2,hh/2),R.uniform(-4,4),1); m[:,2]+=(x,y); L=cv2.warpAffine(np.full((hh,ww),255,np.uint8),m,(1024,768)); b=np.where(cv2.GaussianBlur(np.roll(L,(4,3),(0,1)),(0,0),4)[...,None]>0,(b*(1-.35*cv2.GaussianBlur(np.roll(L,(4,3),(0,1)),(0,0),4)[...,None]/255.)).astype(np.uint8),b); b=np.where(L[...,None]>128,cv2.warpAffine(a,m,(1024,768)),b); cv2.circle(b,(x+ww//2,y+9),5,R.choice(((40,40,200),(180,80,30),(60,150,60))),-1,cv2.LINE_AA)
save("OwnCork",b.astype(np.uint8),roughness_factor=.9)
json.dump(M,open(O+"/materials.json","w"),indent=1); print(len(M))
if len(sys.argv)>2: T=[cv2.resize(cv2.imread(f"{O}/textures/T_{k}.jpg"),(480,360)) for k in M]; cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+3]) for i in range(0,9,3)]))
