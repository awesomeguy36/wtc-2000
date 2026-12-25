"""Original procedural textures (v0.3, 2048 px). No photos used. Tile sizes in metres are set in the import script. usage: make_textures.py outdir"""
import sys, numpy as np, cv2, pathlib
from concurrent.futures import ThreadPoolExecutor
O=pathlib.Path(sys.argv[1]); N=2048; f32=np.float32; J=[]
def noise(f,oct=5,seed=0,ax=(1,1),g=.5):
    R=np.random.default_rng(seed); s=np.zeros((N,N),f32); a=1.
    for o in range(oct):
        nx,ny=[min(2**int(round(np.log2(f*k*2**o))),N) for k in ax]; q=R.random((ny,nx)).astype(f32); q=np.pad(q,((2,2),(2,2)),mode="wrap"); kx,ky=N//nx,N//ny
        z=cv2.resize(q,((nx+4)*kx,(ny+4)*ky),interpolation=cv2.INTER_CUBIC)[2*ky:2*ky+N,2*kx:2*kx+N]; s+=z*a; a*=g
    return (s-s.min())/(s.max()-s.min())
def save(n,rgb): J.append((n,(np.clip(rgb,0,1)*255+.5).astype(np.uint8)[...,::-1]))
def normal(n,h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; v=np.dstack([-dx,-dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); save(n+"_N",v*.5+.5)
def tint(g,c): return g[...,None]*np.array(c,f32)
def step(x,a,b): return np.clip((x-a)/(b-a),0,1)
y,x=np.mgrid[0:N,0:N].astype(f32)
# metal: R long-grain brushing, G soft weathering streaks (vertical), B fine smudges; normal = very shallow waviness of thin sheet (oil canning)
save("Metal",np.dstack([noise(256,3,1,(4,1)),noise(8,5,2,(8,1)),noise(12,6,3)])); normal("Metal",noise(4,2,4),10)
# granite: crystal cells of several minerals
def granite():
    R=np.random.default_rng(5); lab=np.zeros((N,N),f32); n=26000; px=R.integers(0,N,(n,2)); v=R.choice([.42,.8,1.,1.12,1.25],n,p=[.13,.2,.32,.22,.13])
    m=np.ones((N,N),np.uint8); m[px[:,1],px[:,0]]=0; d,l=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); lut=np.ones(l.max()+1,f32); lut[l[px[:,1],px[:,0]]]=v; g=lut[l]
    return cv2.GaussianBlur(g,(0,0),1.0)*(.94+.12*noise(256,3,6))
g=granite(); save("Granite",tint(g*.72,(1,1,1))); normal("Granite",cv2.GaussianBlur(g,(0,0),1.5)*.25+noise(256,3,7)*.4,1.3)
a=noise(8,6,8); f=noise(256,3,9); sp=np.random.default_rng(10).random((N,N)).astype(f32); sp=cv2.GaussianBlur(sp,(0,0),1.3); sp=(sp-sp.mean())/sp.std()
save("Grunge",np.dstack([noise(4,7,11),noise(16,6,12),step(np.abs(noise(5,6,13)-.5),0,.012)]))   # B: thin crack lines
ag=np.clip(.55+.16*sp,.2,1); save("Asphalt",tint(.8*ag+.25*f,(1,1,1))); normal("Asphalt",cv2.GaussianBlur(sp,(0,0),1)*.5+f*.4,2.2)
pits=step(noise(128,3,14),.06,.2); save("Concrete",tint((.84+.14*(a-.5)+.07*(f-.5))*(.75+.25*pits),(1,.995,.975))); normal("Concrete",f*.35+pits*.5,1.6)
wx,wy=noise(3,5,15),noise(3,5,16); mp=lambda q,k:cv2.remap(q,(x+k*wx)%N,(y+k*wy)%N,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
ve=np.abs(noise(4,6,17)-.5); v1=1-step(mp(ve,0),0,.03); v2=1-step(np.abs(noise(9,5,18)-.52),0,.012); save("Marble",(tint(.9+.07*(a-.5),(1,.99,.97))-tint(v1*.05*noise(4,3,22)+v2*.03,(1,.98,.9)))); 
normal("Water",noise(6,5,19),16)
bk=noise(8,6,20,(6,1)); save("Bark",tint(.45+.6*bk,(1,.95,.88))); normal("Bark",bk,7)
# leaf sprig card
def sprig():
    R=np.random.default_rng(21); S=1024; col=np.full((S,S,3),(.16,.25,.08),f32); al=np.zeros((S,S),np.uint8); ims=[]
    tw=[((S*.5,S*.97),(S*.5,S*.1)),((S*.5,S*.7),(S*.16,S*.38)),((S*.5,S*.7),(S*.84,S*.36)),((S*.5,S*.45),(S*.25,S*.14)),((S*.5,S*.45),(S*.76,S*.14))]
    for p,q in tw: cv2.line(al,tuple(map(int,p)),tuple(map(int,q)),255,7); cv2.line(col,tuple(map(int,p)),tuple(map(int,q)),(.2,.15,.09),7)
    for p,q in tw:
        p,q=np.array(p),np.array(q); d=(q-p)/np.linalg.norm(q-p); L_=np.linalg.norm(q-p)
        for t in np.arange(.12,1.02,42/L_):
            for sd in (-1,1):
                an=np.arctan2(d[1],d[0])+sd*R.uniform(.6,1.1); ln=R.uniform(70,105); c=p+(q-p)*t; e=c+ln*np.array([np.cos(an),np.sin(an)]); u=np.linspace(0,1,14); wd=ln*.27*np.sin(np.pi*u**.8); n_=np.array([-np.sin(an),np.cos(an)]); L1=c+np.outer(u,e-c); poly=np.vstack([L1+n_*wd[:,None],(L1-n_*wd[:,None])[::-1]]).astype(np.int32); k=R.uniform(.7,1.15); cv2.fillPoly(al,[poly],255); cv2.fillPoly(col,[poly],(.30*k,.47*k,.13*k)); hf=np.vstack([L1+n_*wd[:,None],L1[::-1]]).astype(np.int32); cv2.fillPoly(col,[hf],(.34*k,.52*k,.16*k)); cv2.line(col,tuple(map(int,c)),tuple(map(int,e)),(.42*k,.58*k,.25*k),2)
    return col,al
c_,al=sprig(); save("Leaf",c_); save("Leaf_M",tint(al/255.,(1,1,1)))
# blossom: five petals with a yellow eye (tinted by vertex colour)
S=256; yy,xx=np.mgrid[0:S,0:S]/(S/2.)-1; r=np.hypot(xx,yy); t=np.arctan2(yy,xx); pet=.62+.3*np.abs(np.cos(2.5*t))**.7; al=(r<pet).astype(f32); eye=np.exp(-(r/.16)**2); shade=.65+.45*r
save("Blossom",tint(shade,(1,1,1))*(1-eye[...,None])+eye[...,None]*np.array([2.2,1.8,.2])); save("Blossom_M",tint(al,(1,1,1)))
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda q:cv2.imwrite(str(O/f"T_{q[0]}.png"),q[1]),J))
print("textures",len(J))
