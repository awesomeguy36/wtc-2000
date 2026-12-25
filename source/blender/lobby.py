# Furnishing of both tower lobbies (v0.9). Tower frame of layout.up(): street doors on the -x side, Concourse on +x, z 0 = street level, MZ = plaza level.
# From photo S41 (1 WTC, 19 Aug 2000, looking south along the east side): marble arches, white vaulted ceiling in dark strips with square crystal lamps, a festival banner in every bay, trees in
# polished steel drums with purple plants, green carpet, dark mats at the doors, a black wood relief on the core wall. The relief (1 WTC) and the woven piece (2 WTC) were works by L. Nevelson and J. Miro:
# only their published sizes and places are used, the shapes here are our own. ESTIMATES: every desk, turnstile, belt, board, bench, phone and sign, and all sizes read from the photo.
def lob(n,x,y,z=0,yaw=0,s=1,g=None,tw=(1,2)):
    for t_ in tw: place(n,*L.up(t_,x,y),z,yaw+90*(t_-1),s,g)
# ---------- ceiling: one shallow vault per lamp
PIT=12.5; NC=8; cells=[((i+.5)*PIT,(j+.5)*PIT) for i in range(-NC,NC) for j in range(-NC,NC)]; cells=[(x,y) for x,y in cells if not(abs(x)<62 and abs(y)<37) and abs(x)+abs(y)<191]
b=B(); n_=6
for x,y in cells:
    h=PIT/2-.22; q=lambda i,j:(x-h+2*h*i/n_,y-h+2*h*j/n_,CEIL-1.9+1.75*(1-(2*i/n_-1)**2)**.5*(1-(2*j/n_-1)**2)**.5)
    for i in range(n_):
        for j in range(n_): b.poly([q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)],"FacetWhite")
b.out("SM_LobbyVault",True,False)
b=B()
for k in range(-NC,NC+1): b.box(k*PIT-.22,-101,CEIL-2.0,k*PIT+.22,101,CEIL-1.88,"DarkMetal","T"); b.box(-101,k*PIT-.22,CEIL-2.0,101,k*PIT+.22,CEIL-1.88,"DarkMetal","T")
def ridge(b,x0,y0,x1,y1,z0,z1,n,d,mt):                         # row of crystal prisms on one side of a lamp
    ux,uy=(x1-x0)/n,(y1-y0)/n; ln=math.hypot(ux,uy); nx,ny=uy/ln*d,-ux/ln*d
    for i in range(n): p=(x0+ux*i,y0+uy*i); q=(p[0]+ux,p[1]+uy); m_=((p[0]+q[0])/2+nx,(p[1]+q[1])/2+ny); b.poly([(*p,z0+.12),(*m_,z0),(*m_,z1),(*p,z1)],mt); b.poly([(*m_,z0),(*q,z0+.12),(*q,z1),(*m_,z1)],mt)
for x,y in cells:
    z=CEIL-3.6; b.box(x-.05,y-.05,z+1.6,x+.05,y+.05,CEIL-.2,"Chrome","TB")
    for r,z0,z1 in ((1.65,z+.5,z+1.6),(1.25,z,z+.5)):
        for a_,c_,d_,e_ in ((-r,-r,r,-r),(r,-r,r,r),(r,r,-r,r),(-r,r,-r,-r)): ridge(b,x+a_,y+c_,x+d_,y+e_,z0,z1,6,.12,"Crystal")
        b.poly([(x-r,y+r,z0+.06),(x+r,y+r,z0+.06),(x+r,y-r,z0+.06),(x-r,y-r,z0+.06)],"Chandelier")
    b.box(x-1.8,y-1.8,z+1.6,x+1.8,y+1.8,z+1.72,"Chrome","")
b.out("SM_LobbyLamps",collide=False)
# ---------- banners: one per bay on the two long sides that face the plaza and the street
for i,n_ in enumerate("ABCD"):
    b=B(); w,h=2.45,14.7; uv_=((0,0),(1,0),(1,1),(0,1)); b.poly([(-w,-.02,0),(w,-.02,0),(w,-.02,h),(-w,-.02,h)],"T_LobbyBanner"+n_,None,uv_); b.poly([(w,.02,0),(-w,.02,0),(-w,.02,h),(w,.02,h)],"T_LobbyBanner"+n_,None,uv_); [b.box(-w-.1,-.06,z,w+.1,.06,z+.1,"Chrome","") for z in (-.1,h)]; b.out("SM_LobbyBanner"+n_,collide=False)
for sx in (1,-1):
    for k in range(18):
        y=-85+10*k
        if abs(y)<90: lob("SM_LobbyBanner"+"ABCD"[(k*(1 if sx>0 else 3)+(k//4))%4],sx*(W-3.1),y,43.6,90*sx)
# ---------- floors: green carpet with a dark line, mats at every door
b=B()
def rug(P,z,mt="LobbyCarpet",line=.35):
    P=ccw(P); cx_,cy_=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)
    if line: b.cap([(p[0]+(line if p[0]>cx_ else -line),p[1]+(line if p[1]>cy_ else -line)) for p in P],z+.010,"DarkGranite")
    b.cap(P,z+.022,mt)
rect=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
for s in (-1,1):
    rug(rect(*((67.6,-41,72.6,41) if s>0 else (-73.5,-41,-67.6,41))),MZ)
    for sx in (-1,1): rug([(sx*68.5,s*46),(sx*86,s*46)]+[(sx*(76+10*math.cos(math.radians(9*v))),s*(78+10*math.sin(math.radians(9*v)))) for v in range(11)]+[(sx*68.5,s*88)],MZ)
    rug(rect(-64,min(s*46.8,s*53.5),64,max(s*46.8,s*53.5)),0)
for r in range(4):
    a=math.radians(90*r); c_,s_=round(math.cos(a)),round(math.sin(a)); t=lambda x,d:(W*s_+x*c_-d*s_,-W*c_+x*s_+d*c_)
    for z in ((0,MZ) if r==3 else (MZ,)):
        if r==3 and z: continue
        for x in range(-25,31,10): p,q=t(x-3.2,2.9),t(x+3.2,12.5 if z else 16); rug(rect(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1])),z,"MatGrey",0)
b.out("SM_LobbyRugs",collide=False); lob("SM_LobbyRugs",0,0)
for m_ in ("SM_LobbyVault","SM_LobbyLamps"): lob(m_,0,0)
# ---------- trees in steel drums
b=B(); b.lathe([(2.55,0),(2.6,.08),(2.6,2.62),(2.66,2.7),(2.66,2.8),(2.45,2.8),(2.45,2.45),(0,2.5)],40,"Chrome"); b.lathe([(2.45,2.46),(0,2.52)],24,"Soil"); b.out("SM_LobbyDrum",True)
RP2=random.Random(77); b=B()
for _ in range(620):
    r=2.75*math.sqrt(RP2.random()); a=RP2.uniform(0,6.283); g=RP2.uniform(.6,1.2); b.col=(.17*g,.055*g,.16*g) if RP2.random()<.86 else (.10*g,.16*g,.07*g); s=RP2.uniform(.16,.34); th=RP2.uniform(.3,1.2); u=Vector((math.cos(a+1.57+RP2.gauss(0,.6)),math.sin(a+1.57+RP2.gauss(0,.6)),0)); w=Vector((math.cos(a)*math.cos(th),math.sin(a)*math.cos(th),math.sin(th))); c=Vector((r*math.cos(a),r*math.sin(a),2.62+.5*(1-(r/2.9)**2)+RP2.uniform(0,.35))); b.poly([c-u*s-w*s,c+u*s-w*s,c+u*s+w*s,c-u*s+w*s],"PlantLeaf",(0.,0.,1.))
me=b.out("SM_LobbyPurple",collide=False,maxd=7000).data; uv=me.uv_layers["UV"].data
for p in me.polygons:
    for li,(U,V) in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv[li].uv=(U,V)
def drumtree(x,y,z,k,s=.39): lob("SM_LobbyDrum",x,y,z); lob("SM_LobbyPurple",x,y,z,k*70); lob(f"SM_Tree{k%3}",x,y,z+2.4,k*50,s*(1.12 if k%3==2 else 1))
k=0
for sx in (-1,1):
    for y in (-78,-66,-51,-39,39,51,66,78):
        if sx<0 and abs(y)>70: continue
        drumtree(sx*(W-9),y,MZ,k,.40 if abs(y) in (39,66) else .35); k+=1
    for x in (-66,-54,-40,40,54,66): drumtree(x,sx*(W-8.5),MZ,k,.37); k+=1
for y in (-62,-48,48,62): drumtree(-W+11,y,0,k,.34); k+=1      # street level
# ---------- wall pieces on the Concourse side of the core
RN=random.Random(1978); b=B(); y=-26.
while y<5.9:                                                   # 1 WTC: black painted wood, 17 x 32 ft (published); boxes, slats, discs and turned pieces of our own arrangement
    w=min(RN.uniform(2.2,4.4),6-y); z=0.
    if 6-(y+w)<1.2: w=6-y
    while z<16.9:
        h=min(RN.uniform(1.8,4.6),17-z); h=17-z if 17-(z+h)<1 else h; d=RN.uniform(.55,1.25); B0=lambda x0,ya,za,x1,yb,zb:b.box(67.02+x0,ya,35.2+za,67.02+x1,yb,35.2+zb,"BlackWood","W")
        B0(0,y,z,.2,y+w,z+h); [B0(.2,*q) for q in ((y,z,d,y+.13,z+h),(y+w-.13,z,d,y+w,z+h),(y,z,d,y+w,z+.13),(y,z+h-.13,d,y+w,z+h))]; m_=RN.randrange(5)
        if m_==0:
            for i in range(int(w/.42)): B0(.2,y+.2+i*.42,z+.15,.35+d*RN.uniform(.3,.8),y+.42+i*.42,z+h-.15-RN.uniform(0,h*.35))
        elif m_==1:
            for i in range(int(h/.5)): B0(.2,y+.15,z+.2+i*.5,.3+d*RN.uniform(.2,.8),y+w-.15-RN.uniform(0,w*.4),z+.45+i*.5)
        elif m_==2:
            cy_,cz_,r=y+w/2,z+h/2,min(w,h)*.36; P=[(cy_+r*math.cos(2*math.pi*i/16),cz_+r*math.sin(2*math.pi*i/16)) for i in range(16)]; xx=67.02+d*.7; b.poly([(xx,p[0],35.2+p[1]) for p in P],"BlackWood"); [b.poly([(67.2,p[0],35.2+p[1]),(67.2,q[0],35.2+q[1]),(xx,q[0],35.2+q[1]),(xx,p[0],35.2+p[1])],"BlackWood") for p,q in zip(P,P[1:]+P[:1])]
        elif m_==3:
            for i in range(3): a=RN.uniform(.15,.7)*w; B0(.2,y+a,z+.2+RN.uniform(0,.4)*h,.3+d*.8,y+a+.35,z+h*RN.uniform(.6,.95)); 
            B0(.2,y+.2,z+h*.35,d,y+w-.2,z+h*.35+.3)
        else:
            for i in range(4): f_=.12+.11*i; B0(.2,y+w*f_,z+h*f_,.2+d*(.2+.2*i),y+w*(1-f_),z+h*(1-f_))
        z+=h
    y+=w
b.out("SM_WallRelief",collide=False); lob("SM_WallRelief",0,0,tw=(1,))
b=B(); b.poly([(67.35,-27.5,34.6),(67.35,7.5,34.6),(67.35,7.5,54.6),(67.35,-27.5,54.6)],"T_WovenPiece",None,((0,0),(1,0),(1,1),(0,1))); b.box(67.02,-27.5,34.6,67.34,7.5,54.6,"BlackWood","WE"); b.out("SM_WallWeave",collide=False); lob("SM_WallWeave",0,0,tw=(2,))
# ---------- desks
def lobbydesk(name,ln,words,wall=True):                       # counter along x, public side -y
    b=B(); b.box(-ln/2,-1.3,.35,ln/2,-.5,3.55,"LobbyMarble","B"); b.box(-ln/2+.1,-1.15,0,ln/2-.1,-.6,.35,"DarkMetal","TB"); b.box(-ln/2-.25,-1.6,3.55,ln/2+.25,-.3,3.72,"DarkGranite",""); b.box(-ln/2,-.5,2.4,ln/2,1.5,2.5,"HotelWood",""); b.box(-ln/2,-1.33,2.9,ln/2,-1.3,3.0,"Chrome","N")
    for s in (-1,1): b.box(s*ln/2,-1.3,0,s*(ln/2-.5),1.6,3.55,"LobbyMarble","B"); b.box(s*(ln/2+.25),-1.6,3.55,s*(ln/2-.6),1.7,3.72,"DarkGranite","")
    n=max(2,int(ln/7.5))
    for i in range(n):
        x=-ln/2+ln*(i+.5)/n; crt(b,x-.9,.35,2.5,90,True); (hq("desk_phone",x+1.35,.6,2.5,90+8*(-1)**i,True) and (hq("paper_tray",x+2.6,.5,2.5,90,True) if i%3==1 else True)) or (b.box(x+.9,.1,2.5,x+1.7,.95,2.68,"PianoBlack","B"),b.box(x+1.0,.2,2.68,x+1.2,.9,2.82,"PianoBlack","B")); b.box(x+2.0,-.2,2.5,x+2.75,.8,2.52+.1*(i%2),"FrameWhite","B"); ochair(b,x,3.1,0,-90+RP2.uniform(-20,20),"PianoBlack")
        b.box(x-1.2,-1.35,3.73,x+.1,-1.0,4.15,"PianoBlack","B") if i%2==0 else b.box(x-.2,-1.3,3.73,x+.6,-.6,3.76,"FrameWhite","B")
    if wall: b.box(-ln/2,6.6,0,ln/2,7.1,8.6,"HotelWood","B"); b.box(-ln/2,6.5,8.6,ln/2,7.2,8.8,"Chrome",""); b.box(-ln/2+.6,6.52,.3,ln/2-.6,6.6,2.6,"PianoBlack","N"); sign(b,words,0,6.55,6.3,.95,"SignWhite",-90)
    b.out(name); hqout("@in:"+name)
lobbydesk("SM_FireDesk",44,"FIRE COMMAND  AND  SECURITY"); lobbydesk("SM_VisitorDesk",38,"VISITOR REGISTRATION")
lob("SM_FireDesk",-72,87,0,0,tw=(1,)); lob("SM_FireDesk",-72,-87,0,180,tw=(2,)); lob("SM_VisitorDesk",-4,78,0,0,tw=(1,)); lob("SM_VisitorDesk",-4,-78,0,180,tw=(2,))
# ---------- turnstiles in front of the express lifts (added after 1993 according to survivors' accounts; form and number are estimates)
b=B(); ba=B()
def glassrun(b,p,q,h=3.5):
    n=max(1,round(math.dist(p,q)/4)); o=lambda t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    for i in range(n+1): x,y=o(i/n); b.box(x-.1,y-.1,0,x+.1,y+.1,h,"Chrome","B")
    for v in (0,): a_,c_=p,q; b.poly([(*a_,.3),(*c_,.3),(*c_,h-.2),(*a_,h-.2)],"ShopGlass"); b.poly([(*c_,.3),(*a_,.3),(*a_,h-.2),(*c_,h-.2)],"ShopGlass")
    bar3(b,(*p,h),(*q,h),.18,"Chrome")
LANES=[]
for g in (-42,0,42):
    for i in range(9):
        x=g+(i-4)*3.7; b.box(x-.45,55,0,x+.45,59.6,3.1,"BrushedSteel","B"); b.box(x-.47,54.95,3.1,x+.47,59.65,3.22,"PianoBlack",""); b.box(x-.2,59.0,3.22,x+.2,59.4,3.5,"PianoBlack","B"); b.box(x-.12,59.05,3.5,x+.12,59.35,3.52,"LiftLight","B")
        if i<8:
            LANES.append(x+1.85)
            for z,l in ((2.6,1.25),(1.9,.95)): bar3(ba,(x+.45,57.3,z),(x+.45+l,57.3,z-.12),.11,"Chrome")
    b.box(g-13,57.2,9.6,g+13,57.6,11.2,"DarkMetal",""); sign(b,"EXPRESS  ELEVATORS",g,57.66,10.0,.95,"SignWhite",90); sign(b,"THANK YOU  FOR  VISITING",g,57.14,10.05,.8,"SignWhite",-90)
    for x in (g-14.8,g+14.8): b.box(x-.1,57.3,3.2,x+.1,57.5,9.9,"Chrome","B")
    bar3(b,(g-14.8,57.4,9.8),(g+14.8,57.4,9.8),.2,"Chrome")
for x0,x1 in ((-26.9,-15.1),(15.1,26.9)): glassrun(b,(x0,57.3),(x1,57.3))
for s in (-1,1): glassrun(b,(s*57.1,57.3),(s*67,57.3)); glassrun(b,(s*67,57.3),(s*67,47))
b.out("SM_Turnstiles"); ba.out("SM_TurnArms",collide=False)
for m_ in ("SM_Turnstiles","SM_TurnArms"): lob(m_,0,0); lob(m_,0,0,0,180)
# ---------- belts, boards, benches, phones, bins, flowers
b=B()
def belt(P):
    for x,y in P: b.lathe([(.55,0),(.55,.08),(.09,.18),(.09,3.1),(.13,3.15),(.13,3.3),(0,3.32)],14,"Chrome",x,y)
    for p,q in zip(P,P[1:]): d=math.dist(p,q); bar3(b,(*p,3.0),(*q,3.0),.02,"FabricBlue",.17)
for y in (64.5,67.5,70.5): belt([(-22+6*i,y) for i in range(6 if y<70 else 5)])
belt([(-22,64.5),(-22,67.5)]); belt([(8,67.5),(8,70.5)])
for x,y,yw in ((-62,66,0),(-38,92,0),(30,92,0),(58,66,0)):
    put(b,x,y,0,yw,[(-3.2,-1.,1.2,3.2,1.,1.55,"Leather",""),(-3.,-.8,1.05,3.,.8,1.2,"Chrome","")]+[(u,-.75,0,u+.15,.75,1.05,"Chrome") for u in (-2.8,2.65)])
b.out("SM_LobbyQueue"); lob("SM_LobbyQueue",0,0,tw=(1,)); lob("SM_LobbyQueue",-8,0,0,180,tw=(2,))
b=B()
for y in (-88,88):
    for x in (-24,-8,8,24): put(b,x,y,MZ,0,[(-3.2,-1.,1.2,3.2,1.,1.55,"Leather",""),(-3.,-.8,1.05,3.,.8,1.2,"Chrome","")]+[(u,-.75,0,u+.15,.75,1.05,"Chrome") for u in (-2.8,2.65)])
for y in (-58,58): put(b,W-17,y,MZ,90,[(-3.2,-1.,1.2,3.2,1.,1.55,"Leather",""),(-3.,-.8,1.05,3.,.8,1.2,"Chrome","")]+[(u,-.75,0,u+.15,.75,1.05,"Chrome") for u in (-2.8,2.65)])
for x,y,z in ((-89,-40,0),(-89,40,0),(90,-34,0),(W-6,-33,MZ),(W-6,33,MZ),(-33,W-6,MZ),(33,-W+6,MZ)): b.lathe([(.8,z),(.8,z+2.4),(.86,z+2.5),(.6,z+2.5),(.6,z+1.9),(0,z+1.9)],22,"Chrome",x,y)
for i in range(7):                                             # pay phones on the Concourse wall
    y=-66+3.1*i; b.box(IN-1.9,y-1.35,1.6,IN-.05,y-1.25,7.0,"PianoBlack",""); b.box(IN-1.9,y+1.25,1.6,IN-.05,y+1.35,7.0,"PianoBlack",""); b.box(IN-1.9,y-1.35,7.0,IN-.05,y+1.35,7.9,"DeepBlue",""); b.box(IN-.8,y-.42,3.4,IN-.05,y+.42,5.4,"BrushedSteel",""); b.box(IN-.95,y-.34,4.2,IN-.8,y-.16,5.2,"PianoBlack",""); b.box(IN-1.2,y-1.1,3.1,IN-.05,y+1.1,3.25,"BrushedSteel",""); sign(b,"PHONE",IN-1.92,y,7.2,.42,"SignWhite",180)
for s in (-1,1): b.box(-67.6,-22.5 if s<0 else -9.5,MZ+7.6,-67.1,-20.5 if s<0 else -7.4,MZ+8.6,"PianoBlack","")
for x,w_,t_ in ((IN-.12,0,"TO CONCOURSE  AND  PATH TRAINS"),): b.box(IN-.6,-22,9.6,IN-.15,22,11.6,"DarkMetal",""); sign(b,t_,IN-.63,0,10.2,1.0,"SignWhite",180)
b.box(-W+3.4,-24,10.2,-W+3.8,24,12,"DarkMetal",""); sign(b,"WEST STREET" ,-W+3.86,0,10.7,1.0,"SignWhite",0) if False else None
b.out("SM_LobbyFixtures"); lob("SM_LobbyFixtures",0,0)
for t_ in (1,2):
    b=B(); 
    for yw in (0,180): 
        a=math.radians(yw); c_,s_=math.cos(a),math.sin(a); P=[(-1.7,-.22),(1.7,-.22)]; b.poly([(P[0][0]*c_-P[0][1]*s_,P[0][0]*s_+P[0][1]*c_,1.6),(P[1][0]*c_-P[1][1]*s_,P[1][0]*s_+P[1][1]*c_,1.6),(P[1][0]*c_-P[1][1]*s_,P[1][0]*s_+P[1][1]*c_,6.13),(P[0][0]*c_-P[0][1]*s_,P[0][0]*s_+P[0][1]*c_,6.13)],f"T_Directory{t_}",None,((0,0),(1,0),(1,1),(0,1)))
    b.box(-1.9,-.2,.4,1.9,.2,6.4,"Chrome",""); b.box(-2.1,-.8,0,2.1,.8,.4,"DarkGranite","B"); b.out(f"SM_Directory{t_}")
    for x,y,yw in ((-30,68,0),(36,68,0),(-30,-68,0),(36,-68,0),(82,-24,90),(-71,14,90)): lob(f"SM_Directory{t_}",x,y,0,yw,tw=(t_,))
    lob(f"SM_Directory{t_}",W-20,-46,MZ,60,tw=(t_,))
json.dump(dict(lanes=LANES),open(os.path.join(OUT,"lobby.json"),"w")); print("LOBBY",{k:v["tris"] for k,v in STATS.items() if "Lobby" in k or k in("SM_LiftCab","SM_Turnstiles","SM_FireDesk","SM_WallRelief")})
