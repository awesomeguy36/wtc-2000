# Summer and Christmas dress of the site (v0.9). Everything here is invented scenery: no record of the real decorations was used. g=summer / xmas follows the theme, g=lights glows when it is Christmas or snowing.
RX=random.Random(1225); SG=lambda n:n.startswith("SM_Flowers")
def bulb(b,p,r,mt):                                            # round bulb with a cap; the tiny ones on twigs stay simple
    x,y,z=p
    if r>=.1:
        n=8 if r>.14 else 6; R=[(.62,-.78),(1,0),(.62,.78)]; P=[[(x+r*q*math.cos(math.tau*i/n),y+r*q*math.sin(math.tau*i/n),z+r*h*1.15) for i in range(n)] for q,h in R]
        for i in range(n):
            j=(i+1)%n; b.poly([P[0][j],P[0][i],(x,y,z-r*1.2)],mt); b.poly([P[2][i],P[2][j],(x,y,z+r*1.2)],mt)
            for k in (0,1): b.poly([P[k][i],P[k][j],P[k+1][j],P[k+1][i]],mt)
        return
    q=[(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z)]
    for i in range(4): b.poly([q[i],q[(i+1)%4],(x,y,z+r*1.3)],mt); b.poly([q[(i+1)%4],q[i],(x,y,z-r*1.3)],mt)
def bow(b,p,s,yaw):
    a=math.radians(yaw); c,sn=math.cos(a),math.sin(a); t=lambda u,v,w:(p[0]+u*c-v*sn,p[1]+u*sn+v*c,p[2]+w)
    for q in ([(0,-.05,0),(-s,-.2,.55*s),(-s*1.05,-.12,-.35*s)],[(0,-.05,0),(s*1.05,-.12,-.35*s),(s,-.2,.55*s)],[(0,-.06,0),(-.55*s,-.1,-1.5*s),(-.15*s,-.1,-1.55*s)],[(0,-.06,0),(.15*s,-.1,-1.55*s),(.55*s,-.1,-1.5*s)]): P=[t(*v) for v in q]; b.poly(P,"RibbonRed"); b.poly(P[::-1],"RibbonRed")
    b.box(p[0]-.16*s,p[1]-.16*s,p[2]-.16*s,p[0]+.16*s,p[1]+.16*s,p[2]+.16*s,"RibbonRed","")
# ---------- winter trees: the same trees without leaves, wrapped in warm lights
for tn,ln_ in (("Tree0","0"),("Tree1","1"),("Tree2","2"),("Birch","Birch")):
    me=bpy.data.objects["SM_"+tn].data; mats=[m.name for m in me.materials]; bb=B(); bl=B(); lv=[]
    for p in me.polygons:
        q=[tuple(c/FT for c in me.vertices[v].co) for v in p.vertices]
        if mats[p.material_index]=="Leaves": lv.append(tuple(sum(v[k] for v in q)/len(q) for k in range(3)))
        else: bb.poly(q,mats[p.material_index])
    bb.out("SM_BareTree"+ln_)
    for p in RX.sample(lv,min(len(lv),420 if ln_!="Birch" else 170)): bulb(bl,p,.085,"FestiveWarm")
    for k in range(70 if ln_!="Birch" else 0): a=k*.55; z=.8+k*.14; bulb(bl,((.62-.012*k)*math.cos(a),(.62-.012*k)*math.sin(a),z),.06,"FestiveWarm")
    bl.out("SM_TreeLights"+ln_,collide=False)
# red winter plants for the tubs and rings
def winter(name,src):
    me=bpy.data.objects[src].data; b=B(); mats=[m.name for m in me.materials]
    for p in me.polygons:
        g=RX.uniform(.7,1.15); m_=mats[p.material_index]; b.col=((.62*g,.03*g,.03*g) if m_=="Blossom" else (.05*g,.17*g,.06*g)); b.poly([tuple(c/FT for c in me.vertices[v].co) for v in p.vertices],m_,(0.,0.,1.),((0,0),(1,0),(1,1),(0,1)))
    b.out(name,collide=False,maxd=9000)
winter("SM_WinterSeg","SM_FlowersSeg"); winter("SM_WinterTub","SM_FlowersTub")
o_=bpy.data.objects["SM_H_LampBanners"].copy(); o_.data=o_.data.copy(); o_.name=o_.data.name="SM_WinterBanners"; bpy.context.scene.collection.objects.link(o_)   # the same banners in winter colours

for i_,m_ in enumerate(o_.data.materials):
    if m_.name.startswith("T_Banner"): o_.data.materials[i_]=mat("T_BannerX"+m_.name[-1])
STATS["SM_WinterBanners"]=dict(STATS["SM_H_LampBanners"],hash=STATS["SM_H_LampBanners"]["hash"]+"X",mats=[m_.name for m_ in o_.data.materials])
new=[]; TREES=("SM_Tree0","SM_Tree1","SM_Tree2","SM_Birch"); tn_=lambda n,w:"SM_"+w+n[3:].replace("Tree","")
for p in PL:
    n=p["mesh"]; inside=any(abs(p["x"]/FT-c[0])<W and abs(p["y"]/FT-c[1])<W for c in (L.T1,L.T2))
    if n in("SM_FlowersSeg","SM_FlowersTub"): p["g"]="summer"; new.append(dict(p,mesh=n.replace("Flowers","Winter"),g="xmas"))
    elif n=="SM_H_LampBanners": p["g"]="summer"; new.append(dict(p,mesh="SM_WinterBanners",g="xmas"))
    elif n in TREES and not inside: p["g"]="summer"; new.append(dict(p,mesh=tn_(n,"BareTree"),g="xmas")); new.append(dict(p,mesh=tn_(n,"TreeLights"),g="lights"))
    elif n in("SM_Tree0","SM_Tree1","SM_Tree2") and p["z"]<30: new.append(dict(p,mesh=n.replace("Tree","TreeLights"),g="lights"))
PL+=new
_st=HRDY+"/stage-v2/placements.json"; STJ=json.load(open(_st)) if os.path.exists(_st) else None      # WTC Helper's stage: rooms.py brings the meshes in
if STJ:
    _rm={(q["mesh"],round(q["x"],1),round(q["y"],1)) for q in STJ["remove"]}; n_=len(PL)      # what stands in the way goes in summer only
    PL[:]=[q for q in PL if not((q["mesh"],round(q["x"],1),round(q["y"],1)) in _rm and q.get("g")=="summer")]
    for q in PL:
        if (q["mesh"],round(q["x"],1),round(q["y"],1)) in _rm and not q.get("g"): q["g"]="xmas"
    # estimated evening light: warm lamps under the front truss, one wash from the back truss, one over the first rows
    for x_,y_,z_,lm_ in ((6.6,25.8,12.7,60000),(6.6,29.57,12.7,60000),(6.6,33.4,12.7,60000),(1.6,29.57,12.6,30000),(12.5,29.57,13.2,42000)): LT.append(dict(k="stage",p=(x_/FT,y_/FT,z_/FT),lm=lm_))
    print("RESULT stage",len(STJ["placements"]),"pieces; cleared",n_-len(PL))
for p in [] if STJ else PQ0 if "PQ0" in globals() else [q for q in PJ["placements"] if q["group"]=="summer_concert"]: PL.append(dict(mesh=p["mesh"],x=p["x"],y=p["y"],z=p["z"],yaw=p["yaw"]%360,s=p["s"],g="summer"))
# ---------- the big tree on the plaza and one in each lobby: 56 ft and 22 ft
def fir(name,H_,seed,mixed=True):
    R_=random.Random(seed); b=B(); bl=B(); b.lathe([(.022*H_,0),(.018*H_,H_*.3),(.002*H_,H_*.97)],10,"Bark"); R0=H_*.235; n=int(230+H_*8); k=(H_/56)**.62
    for i in range(n):
        t=(i+.5)/n; z=H_*(.085+.89*t**1.12); ln=R0*(1-t)**.86*R_.uniform(.86,1.08)+.25*k; a=i*2.39996+R_.gauss(0,.08); d=Vector((math.cos(a),math.sin(a),0)); s=Vector((-d.y,d.x,0)); m_=max(3,int(ln/(.95*k))); prev=Vector((0,0,z))
        for j in range(m_):
            f_=(j+1)/m_; c=d*(ln*f_)+Vector((0,0,z+ln*(.10*f_-.42*f_*f_))); w=(.95*(1-f_*.55)+.25)*k*1.15; u=(c-prev); g=R_.uniform(.55,1.15)*(.55+.55*f_); b.col=(.045*g,.12*g,.05*g)
            for q in (-1,1): dn=Vector((0,0,-.30*w)); P=[prev,prev+s*q*w*1.15+u*.45+dn,c+s*q*w*.85+u*.35+dn,c+u*.10]; b.poly(P if q<0 else P[::-1],"FirNeedles",(d.x*.6,d.y*.6,.75))
            if R_.random()<.55: bulb(bl,tuple(c+s*R_.uniform(-.5,.5)*w+Vector((0,0,.12*k))),.12*k if not mixed else .13*k,["FestiveWarm","FestiveWarm","FestiveWarm","FestiveRed","FestiveGreen","FestiveBlue"][R_.randrange(6)] if mixed else "FestiveWarm")
            prev=c
        if i%5==0: r=.34*k; c=d*(ln*.93)+Vector((0,0,z+ln*(.093-.36)-.45*k)); b.lathe([(0,c.z-r),(r*.7,c.z-r*.7),(r,c.z),(r*.7,c.z+r*.7),(0,c.z+r)],10,["OrnamentRed","Brass","OrnamentRed","Chrome"][(i//5)%4],c.x,c.y)
    z=H_*.985
    for i in range(5): a0,a1,a2=[math.radians(90+72*i+q) for q in (-36,0,36)]; o=lambda a,r:(r*k*math.cos(a),0,z+1.6*k+r*k*math.sin(a)); [b.poly(q,"StarGlow") for v in (.35*k,-.35*k) for q in ([(0,v,z+1.6*k),o(a0,.75),o(a1,1.9)][::1 if v<0 else -1],[(0,v,z+1.6*k),o(a1,1.9),o(a2,.75)][::1 if v<0 else -1])]
    b.lathe([(H_*.075,0),(H_*.07,.9*k),(0,.95*k)],20,"RibbonRed"); b.out(name); bl.out(name+"Lights",collide=False)
def gifts(name,n,r0,r1,seed,k=1.):
    R_=random.Random(seed); b=B()
    for i in range(n):
        a=2*math.pi*i/n+R_.uniform(-.1,.1); r=R_.uniform(r0,r1); w,d,h=[R_.uniform(.8,1.9)*k for _ in range(3)]; yw=R_.uniform(0,90); m_=["RibbonRed","FabricBlue","Brass","ChairGreen","FrameWhite"][R_.randrange(5)]; rb="Brass" if m_!="Brass" else "RibbonRed"; put(b,r*math.cos(a),r*math.sin(a),0,yw,[(-w/2,-d/2,0,w/2,d/2,h,m_),(-w/2-.02,-.08,0,w/2+.02,.08,h+.03,rb),(-.08,-d/2-.02,0,.08,d/2+.02,h+.03,rb)])
    b.out(name)
fir("SM_BigFir",56,7); fir("SM_LobbyFir",22,8,False); gifts("SM_BigGifts",22,6.5,11,3,1.5); gifts("SM_LobbyGifts",16,2.4,4.6,4)
TX,TY=52,98; b=B(); b.lathe([(14.2,0),(14.2,.5),(13.8,.5),(13.8,0)],48,"PlanterStone"); b.out("SM_FirRim")
for n_,g_ in (("SM_BigFir","xmas"),("SM_BigFirLights","lights"),("SM_BigGifts","xmas"),("SM_FirRim","xmas")): place(n_,TX,TY,P0,0,1,g_)
for t_,y in ((1,68),(2,-68)):
    for n_,g_ in (("SM_LobbyFir","xmas"),("SM_LobbyFirLights","xmas"),("SM_LobbyGifts","xmas")): lob(n_,48,y,0,20,1,g_,(t_,))
# ---------- light strings between the ring lamps, down to the plaza corners, along the tower doors
def strand(name,d,sag,n,mts,drop=0):
    b=B(); f_=lambda t:(d*t,0,-4*sag*t*(1-t)); [bar3(b,f_(i/20),f_((i+1)/20),.035,"PianoBlack") for i in range(20)]
    for i in range(n): p=f_((i+.5)/n); bulb(b,(p[0],p[1],p[2]-.16),.16,mts[i%len(mts)])
    b.out(name,collide=False)
seg_=360/L.SEG_N; ch_=2*L.LAMP_R*math.sin(math.radians(seg_/2)); strand("SM_StrandRing",ch_,5.5,44,["FestiveWarm"]); strand("SM_StrandMix",ch_,3.2,36,["FestiveWarm","FestiveRed","FestiveWarm","FestiveGreen"])
for k in range(L.SEG_N):
    a=math.radians(L.SEG_A0+seg_*k); x,y=fx+L.LAMP_R*math.cos(a),fy+L.LAMP_R*math.sin(a); yw=L.SEG_A0+seg_*(k+.5)+90; place("SM_StrandRing",x,y,P0+33,yw,1,"lights"); place("SM_StrandMix",x,y,P0+28.5,yw,1,"lights")
b=B(); R_=random.Random(3)                                     # wreath, front to -y
for i in range(260):
    a=R_.uniform(0,6.283); r=2.1+R_.gauss(0,.22); c=Vector((r*math.cos(a),-.25+R_.uniform(-.2,.15),r*math.sin(a))); g=R_.uniform(.6,1.2); b.col=(.045*g,.13*g,.05*g); u=Vector([R_.gauss(0,1) for _ in range(3)]).normalized(); w=u.orthogonal().normalized(); s=.32; P=[c-u*s-w*s*.4,c+u*s-w*s*.4,c+u*s+w*s*.4,c-u*s+w*s*.4]; b.poly(P,"FirNeedles",(0.,-1.,.2)); b.poly(P[::-1],"FirNeedles",(0.,-1.,.2))
for i in range(12): a=2*math.pi*i/12; p=(2.1*math.cos(a),-.5,2.1*math.sin(a)); b.lathe([(0,p[2]-.14),(.14,p[2]),(0,p[2]+.14)],6,"OrnamentRed",p[0],p[1])
bow(b,(0,-.55,-2.0),1.1,0); b.out("SM_Wreath",collide=False)
b=B(); [bulb(b,(2.1*math.cos(i*.2094),-.58,2.1*math.sin(i*.2094)),.075,"FestiveWarm") for i in range(30)]; b.out("SM_WreathLights",collide=False)
b=B()                                                          # outline of one door bay: up the columns and over the arch
for i in range(24): bulb(b,(-3.35,-.12,.8+i*.72),.10,"FestiveWarm"); bulb(b,(3.35,-.12,.8+i*.72),.10,"FestiveWarm")
for i in range(14): u=-1+2*(i+.5)/14; bulb(b,(3.35*u,-.12,16.4+.55*(1-u*u)),.10,"FestiveWarm")
b.out("SM_DoorLights",collide=False)
for ti,(cx,cy) in enumerate((L.T1,L.T2)):
    for r in range(4):
        if r==(3,0)[ti]: continue
        a=math.radians(90*r); t=lambda x,d:(cx+W*math.sin(a)+x*math.cos(a)+d*math.sin(a),cy-W*math.cos(a)+x*math.sin(a)-d*math.cos(a))
        for i in range(-3,3): place("SM_DoorLights",*t(10*i+5,1.0),P0,90*r,1,"lights")
        for i in (-3,-1,1,3): place("SM_Wreath",*t(10*i,1.45),P0+13,90*r,1,"xmas"); place("SM_WreathLights",*t(10*i,1.45),P0+13,90*r,1,"lights")
for t_ in (1,2):                                               # wreaths inside, on the core above the mezzanine
    for y in (-32,32): lob("SM_Wreath",68.1,y,MZ+12,90,1.6,"xmas",(t_,)); lob("SM_WreathLights",68.1,y,MZ+12,90,1.6,"xmas",(t_,))
for x,y in ((TX,TY),(TX+13,TY+8),(TX-10,TY-10)): LT.append(dict(k="fest",p=(x+(9 if x==TX else 0),y,P0+(10 if x==TX else 22))))
for i,(x,y) in enumerate(L.TREES): i%2==0 and LT.append(dict(k="fest",p=(x,y,P0+13)))
for k in range(0,L.SEG_N,2): a=math.radians(L.SEG_A0+seg_*(k+.5)); LT.append(dict(k="fest",p=(fx+82*math.cos(a),fy+82*math.sin(a),P0+20)))
# ---------- falling snow: 13,000 flakes in a 26 m box; the vertex colour holds each flake's place, the material moves it
b=B(); S_=26/FT; R_=random.Random(12)
for _ in range(13000):
    c=(R_.random(),R_.random(),R_.random()); c=tuple(round(v*255)/255 for v in c); b.col=c; o=Vector(c)*S_-Vector((S_/2,S_/2,S_/2)); u=Vector([R_.gauss(0,1) for _ in range(3)]).normalized(); w=u.orthogonal().normalized(); s=R_.uniform(.012,.024); b.poly([o-u*s-w*s,o+u*s-w*s,o+u*s+w*s,o-u*s+w*s],"SnowFlake",(0.,0.,1.))
b.out("SM_SnowFlakes",collide=False); place("SM_SnowFlakes",0,0,-400)
print("THEMES",{k:v["tris"] for k,v in STATS.items() if any(w in k for w in("Fir","Winter","Wreath","Strand","TreeLights","BareTree","Snow"))})

# ---------- shovelled and drifted snow at Christmas: heaps along planters, benches, posts and the plaza walls. Places ESTIMATED
from mathutils import noise as _nz
def heap(name,lx,ly,h,seed):
    b=B(); n,m=36,12; P=lambda i,j:(lambda a,r:(lambda k:(lx*k*r*math.cos(a),ly*k*r*math.sin(a),-.08+max(0,(1-r*r))**1.25*h*(1+.75*_nz.noise(Vector((lx*r*math.cos(a)*.55+seed*7,ly*r*math.sin(a)*.55,seed)))+.25*_nz.noise(Vector((lx*r*math.cos(a)*2.1,ly*r*math.sin(a)*2.1+seed*3,seed)))) ))(1+.22*_nz.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,seed*5)))))(2*math.pi*(i%n)/n,j/m)
    for i in range(n):
        for j in range(m): q=[P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j)]; q=q[:3] if j==0 else q; b.poly(q,"SnowPile")
    b.out(name,smooth=True,collide=False,maxd=26000)
for k_,(lx,ly,h) in enumerate(((4.2,1.7,1.15),(6.5,2.1,1.5),(2.6,1.9,.95),(10,2.2,1.1))): heap(f"SM_SnowHeap{k_}",lx,ly,h,k_+1)
_r=random.Random(12); _free=lambda x,y:math.hypot(x-fx,y-fy)>L.RING_OUT+6 and math.hypot(x-TX,y-TY)>19 and not any(abs(x-c[0])<W+4 and abs(y-c[1])<W+4 for c in (L.T1,L.T2))
for x,y in L.PLANTERS:
    for q in range(2):
        a=_r.uniform(0,360); u,v=x+7.4*math.cos(math.radians(a)),y+7.4*math.sin(math.radians(a))
        if _free(u,v): place(f"SM_SnowHeap{_r.randrange(3)}",u,v,P0,a+90,_r.uniform(.7,1.1),"xmas")
for x,y in list(L.FLAGS)+list(L.SPEAKER_POSTS):
    if _free(x,y): place("SM_SnowHeap2",x+_r.uniform(-.6,.6),y+_r.uniform(-.6,.6),P0,_r.uniform(0,360),_r.uniform(.6,.95),"xmas")
for p,q in edges(DECK):                                       # drifts at the foot of the parapet
    ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln
    if ln<40 or any(all(max(abs(e[0]-c[0]),abs(e[1]-c[1]))<W+2 for e in (p,q)) for c in (L.T1,L.T2)): continue
    for i in range(int(ln//26)):
        s_=13+i*26+_r.uniform(-7,7); u,v=p[0]+ux*s_-uy*2.6,p[1]+uy*s_+ux*2.6
        if s_<ln-8 and _free(u,v) and not any(math.hypot(u-c[0],v-c[1])<c[2]/2+14 for c in STAIRS) and not any(pip((u,v),w_) for w_ in (L.WTC3,L.WTC4,L.WTC5,L.WTC6)): place(f"SM_SnowHeap{(1,3)[i%2]}",u,v,P0,math.degrees(math.atan2(uy,ux)),_r.uniform(.7,1.1),"xmas")
print("RESULT snow heaps",sum(p["mesh"].startswith("SM_SnowHeap") for p in PL))
