"""Deterministic plaza crowd shared by the Windows and browser versions -> export/crowd.json. Metres, x east, y north, z up; yaw = direction faced (0 east, 90 north).
Walkers follow closed loops as a pure function of time, so everybody in a room sees the same people in the same place. Head count and positions are invented scenery, not a record."""
import json,math,random,os,sys
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R); import layout as L
rnd=random.Random(2000); FT=L.FT; P=L.PLAZA; fx,fy=L.FOUNTAIN; ZL=P-L.RING_DROP
SUIT_M=["Business_Male_01","Business_Male_02","Business_Male_03","Business_Male_05"]; SUIT_F=["Business_Female_01","Business_Female_02","Business_Female_03","Business_Female_04"]
MEN=SUIT_M+["Male_Adult_02","Male_Adult_03","Male_Adult_07","Male_Adult_08","Male_Adult_14"]; WOMEN=SUIT_F+["Female_Adult_05","Female_Adult_09","Female_Adult_13","Female_Adult_15"]
bag=[]
def who():
    global bag
    if not bag: bag=MEN+WOMEN; rnd.shuffle(bag)
    return bag.pop()
sex=lambda a:"f" if "Female" in a else "m"; out=[]
AN=json.load(open(R+"/web/public/people/anims.json")); SPD={k:abs(v["root1"][1])/(v["frames"]/v["fps"]) for k,v in AN.items() if "_walk_" in k}      # ground speed of every walk, so feet do not slide
GAITS=dict(m=["walk_neutral","walk_neutral_01","walk_neutral_02","walk_neutral","walk_neutral_02","walk_slow_01","walk_stroll_01","walk_stroll_02","walk_fast_01"],f=["walk_neutral","walk_neutral_01","walk_neutral_02","walk_neutral_03","walk_neutral_02","walk_slow_01","walk_stroll_01","walk_stroll_02","walk_fast_01"]); gb=dict(m=[],f=[])
def gait(a):
    g=sex(a)
    if not gb[g]: gb[g]=GAITS[g][:]; rnd.shuffle(gb[g])
    return gb[g].pop()
def add(kind,a,anim,x,y,z,yaw,**k): out.append(dict(a=a,k=kind,anim=f"{sex(a)}_{anim}",x=round(x*FT,3),y=round(y*FT,3),z=round(z*FT,3),yaw=round(yaw%360,1),t=round(rnd.uniform(0,30),2),**k))
BL=[L.WTC3,L.WTC4,L.WTC5,L.WTC6]; W=L.T_REF/2
def inside(p,poly):
    c=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: c=not c
    return c
def segd(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.dist(p,(a[0]+t*dx,a[1]+t*dy))
pol=lambda r,a:(fx+r*math.cos(math.radians(a)),fy+r*math.sin(math.radians(a))); seg=360/L.SEG_N
OB=[(fx,fy,L.RING_OUT+2)]+[(*L.GRANITE,17),(*L.STEEL,9),(*L.MEMORIAL,9)]+[(x,y,6) for x,y in L.CAFE]+[(x,y,8) for x,y,_ in L.STALLS]+[(x,y,6) for x,y,_ in L.CARTS]+[(x,y,2) for x,y in L.FLAGS+L.SPEAKER_POSTS]+[(x,y,4) for x,y in L.SHRUBS]+[(x,y,8) for x,y in L.PLANTERS]+[(x,y,5) for x,y,_ in L.BENCHES]+[(x,y,2.5) for x,y in L.TREES]
PACK=json.load(open(R+"/plaza_pack/placements_plaza.json")); OB+=[(p["x"]/FT,p["y"]/FT,3.5) for p in PACK["placements"] if p["group"]=="signs"]+[(fx,fy,90),(52,98,17)]+[(p["x"]/FT,p["y"]/FT,12) for p in PACK["placements"] if p["group"]=="summer_concert"]    # the fountain rings are for sitting, walkers go round
for k in range(L.SEG_N):
    a=L.SEG_A0+seg*k; OB+=[(*pol(L.LAMP_R,a),2),(*pol(L.LAMP_R+1,a+3),2)]+[(*pol(r,a+d),4) for r,d in L.TUBS]+[(*pol(83 if d>0 else 85,a+d*1.35),5) for d in (9,-13)]
BED=[]; STG=R+"/../helper/ready/stage-v2"; STG=STG if os.path.exists(STG+"/placements.json") else None; SHOW=(-7,66,74,129)      # stage, seats and mixing desk of the summer concert
if STG: BED.append(SHOW)
for p,q in((L.a(1006,822),L.a(1108,902)),(L.a(640,302),L.a(800,350))): x0,x1=sorted((p[0],q[0])); y0,y1=sorted((p[1],q[1])); BED.append((x0-2,y0-2,x1+2,y1+2))
def free(p,m=1.6):
    if not(-20<p[0]<548 and -110<p[1]<292): return False
    for c in(L.T1,L.T2):
        if abs(p[0]-c[0])<W+m+3 and abs(p[1]-c[1])<W+m+3: return False
    if any(x0<p[0]<x1 and y0<p[1]<y1 for x0,y0,x1,y1 in BED): return False
    if any(math.dist(p,o[:2])<o[2]+m for o in OB): return False
    for b in BL:
        if inside(p,b) or min(segd(p,u,v) for u,v in zip(b,b[1:]+b[:1]))<m+3: return False
    return True
taken=[]
def claim(p,r=2.6):
    if any(math.dist(p,q)<r for q in taken): return False
    taken.append(p); return True
# seated on the ring benches, singly and in pairs
for k in range(L.SEG_N):
    a0=L.SEG_A0+seg*k
    for d in rnd.sample([-11,-8.6,-4,-1.7,3,5.4,9.5,11.8],3):
        a=a0+d; r=L.RING_IN-1.25; add("sit",who(),rnd.choice(["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"]),fx+r*math.cos(math.radians(a)),fy+r*math.sin(math.radians(a)),ZL,a+180)
for x,y in L.CAFE:                                          # two or three at most tables
    base=(x*7+y*13)%90
    for i in rnd.sample(range(4),rnd.choice([0,1,2,2,3])): a=math.radians(45+90*i+base); add("sit",who(),rnd.choice(["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"]),x+2.3*math.cos(a),y+2.3*math.sin(a),P,45+90*i+base+180)
for x,y,a in L.BENCHES[:7]:
    s=rnd.choice([-1.8,1.6]); add("sit",who(),"sit_chair_idle_neutral_01",x+s*math.cos(math.radians(a)),y+s*math.sin(math.radians(a)),P,a+rnd.choice([90,-90]))
if STG:                                                     # audience on the folding chairs, the band on the stage
    for q_ in rnd.sample(json.load(open(STG+"/seats.json")),64): add("sit",who(),rnd.choice(["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"]),q_["x"]/FT,q_["y"]/FT,q_["z"]/FT,q_["yaw"],g="summer")
    for q_ in json.load(open(STG+"/band_places.json")): add("sit" if q_["seated"] else "stand",who(),"sit_chair_idle_neutral_01" if q_["seated"] else "gestic_talk_relaxed_01" if q_["role"]=="singer" else "idle_neutral_01",q_["x"]/FT,q_["y"]/FT,q_["z"]/FT,q_["yaw"],g="summer")
for q_ in [] if STG else rnd.sample(PACK["seats"],16): add("sit",who(),rnd.choice(["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"]),q_["x"]/FT,q_["y"]/FT,P,q_["yaw"],g="summer")
# customers and vendors
for x,y,a in L.CARTS:
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); add("stand",rnd.choice(["Male_Adult_08","Male_Adult_14","Female_Adult_13"]),"idle_neutral_01",x-2.6*c,y-2.6*s,P,a)
    for i in range(rnd.choice([1,2,3])): p=(x+(3.6+2.9*i)*c+.4*(i%2),y+(3.6+2.9*i)*s); claim(p,2); add("stand",who(),"idle_neutral_03" if i else "gestic_talk_neutral_01",*p,P,a+180)
for x,y,a in L.STALLS:
    add("stand","Female_Adult_09","idle_neutral_01",x,y+.9,P,a)
    for d in(-35,10,50): t=math.radians(a+d); add("stand",who(),rnd.choice(["idle_neutral_03","gestic_listen_neutral_01"]),x+7.4*math.cos(t),y+7.4*math.sin(t),P,a+d+180)
# standing groups
n=0
while n<13:
    p=(rnd.uniform(0,540),rnd.uniform(-90,285)); size=rnd.choice([1,2,2,2,3])
    if math.dist(p,(330,60))<16 or not free(p,4) or not claim(p,24): continue
    b=rnd.uniform(0,360); n+=1
    for i in range(size):
        t=b+360*i/size; r=0 if size==1 else 1.45 if size==2 else 1.75; an=rnd.choice(["cell_phone_talk_01","idle_neutral_03"]) if size==1 else ("gestic_talk_neutral_02" if i==0 else rnd.choice(["gestic_listen_neutral_01","gestic_talk_relaxed_01"]))
        add("stand",who(),an,p[0]+r*math.cos(math.radians(t)),p[1]+r*math.sin(math.radians(t)),P,t+180)
# walkers: loops out and back between doors, stairs and arcades, kept clear of everything above
PORT=[(2,130),(2,205),(60,-55),(150,-55),(340,-100),(545,104),(545,96),(346,170),(180,290),(70,290),(250,25),(372,45),(20,20),(340,220),(520,48)]
def loop(a,b,h=1.7,via=None):
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); L_=math.dist(a,b); c0,c1=math.dist(a,(fx,fy)),math.dist(b,(fx,fy)); pts=[a]+([via] if via else []); d=999 if via else segd((fx,fy),a,b)
    if d<95:                                                # go round the fountain
        t0,t1=[math.atan2(q[1]-fy,q[0]-fx) for q in(a,b)]; dd=(t1-t0+math.pi)%(2*math.pi)-math.pi; n=max(2,int(abs(dd)/.16)); rr=rnd.uniform(98,124)
        for i in range(1,n): pts.append((fx+rr*math.cos(t0+dd*i/n),fy+rr*math.sin(t0+dd*i/n)))
    pts.append(b); s=[]                                     # resample, smooth, then offset to both sides
    for p,q in zip(pts,pts[1:]):
        k=max(1,int(math.dist(p,q)/3)); s+=[(p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k) for i in range(k)]
    s.append(b)
    for _ in range(14): s=[s[0]]+[((s[i-1][0]+2*s[i][0]+s[i+1][0])/4,(s[i-1][1]+2*s[i][1]+s[i+1][1])/4) for i in range(1,len(s)-1)]+[s[-1]]
    def off(g):
        r=[]
        for i,p in enumerate(s): u,v=s[max(0,i-1)],s[min(len(s)-1,i+1)]; l=math.dist(u,v); r.append((p[0]-(v[1]-u[1])/l*g,p[1]+(v[0]-u[0])/l*g))
        return r
    r1,r2=off(-h),off(h)[::-1]
    def cap(p,q): m_=((p[0]+q[0])/2,(p[1]+q[1])/2); a0=math.atan2(p[1]-m_[1],p[0]-m_[0]); return [(m_[0]+h*math.cos(a0+math.pi*i/6),m_[1]+h*math.sin(a0+math.pi*i/6)) for i in range(1,6)]
    return r1+cap(r1[-1],r2[0])+r2+cap(r2[-1],r1[0])
def straight(p,q): return p
def walker(w,q,z):                                          # one person on a closed path given in feet
    an=gait(w); sp=SPD[f"{sex(w)}_{an}"]*rnd.uniform(.96,1.05); pts=[(round(x*FT,3),round(y*FT,3)) for x,y in q]; pts=[p for i,p in enumerate(pts) if p!=pts[i-1]]
    ln=sum(math.dist(p,r) for p,r in zip(pts,pts[1:]+pts[:1])); add("walk",w,an,*q[0],z,0,path=pts,len=round(ln,3),speed=round(sp,4),rate=round(sp/SPD[f"{sex(w)}_{an}"],4),off=round(rnd.uniform(0,ln),2))
walk=0; tries=0; N=44
while walk<N and tries<20000:
    tries+=1; a,b=[(p[0]+rnd.uniform(-10,10),p[1]+rnd.uniform(-10,10)) for p in rnd.sample(PORT,2)]
    if math.dist(a,b)<90 or not free(a) or not free(b): continue
    via=(rnd.uniform(0,540),rnd.uniform(-90,285)) if rnd.random()<.75 else None
    if via and (math.dist(a,via)+math.dist(via,b)>1.35*math.dist(a,b) or segd((fx,fy),a,via)<92 or segd((fx,fy),via,b)<92): continue
    q=loop(a,b,1.7,via)
    if not all(free(p,.9) and not any(math.dist(p,t)<2.6 for t in taken) for p in q): continue
    walker(who(),q,P); walk+=1
# hotel lobby and greenhouse (v0.5): staff and guests, positions invented. Same local frame as blender/hotel.py
w0,w1=L.WTC3[5],L.WTC3[4]; hl=math.dist(w0,w1); hu=((w1[0]-w0[0])/hl,(w1[1]-w0[1])/hl); hw=lambda s,t:(w0[0]+hu[0]*(s+L.HOTEL_IN)-hu[1]*t,w0[1]+hu[1]*(s+L.HOTEL_IN)+hu[0]*t); ha=math.degrees(math.atan2(hu[1],hu[0]))
HOTELWALK=[]
def guest(kind,a,anim,s,t,z,yaw): add(kind,a,anim,*hw(s,t),z,yaw+ha)
HJ=json.load(open(R+"/export/hotel.json")); S1_,S2_="sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"
def Q(px,py):                                                # ground plan S42 (hotel2.py), px to room frame
    X=(px-400)/3.118+L.T1[0]; Y=L.T1[1]-L.T_REF/2-(py-67)/3.118; d=(X-w0[0],Y-w0[1]); return (d[0]*hu[0]+d[1]*hu[1]-L.HOTEL_IN,-d[0]*hu[1]+d[1]*hu[0])
for a,s,t,y in (("Business_Female_02",154.3,29,180),("Business_Male_03",154.3,36,180),("Business_Female_04",154.3,44,180)): guest("stand",a,"idle_neutral_01",s,t,0,y)     # behind the desk
for a,an,s,t,y in (("Business_Male_05","gestic_talk_neutral_01",147.4,29.5,0),("Female_Adult_09","idle_neutral_03",147,36.4,0),("Male_Adult_08","idle_neutral_03",143.5,37,8),("Business_Male_01","cell_phone_talk_01",128,18,200)): guest("stand",a,an,s,t,0,y)
for (px,py),a,an,y in (((330,730),"Male_Adult_03","gestic_talk_neutral_02",40),((337,725),"Business_Female_01","gestic_listen_neutral_01",220),((362,745),"Business_Male_02","idle_neutral_01",180),((372,618),"Business_Male_03","idle_neutral_01",195),((318,790),"Female_Adult_13","idle_neutral_03",180),((355,300),"Business_Male_05","gestic_talk_neutral_01",10),((362,299),"Business_Female_03","gestic_listen_neutral_01",190),((381,372),"Male_Adult_07","idle_neutral_03",70),((385,520),"Female_Adult_05","cell_phone_talk_01",150)): guest("stand",a,an,*Q(px,py),0,y)
for i,(x,y,w) in enumerate(HJ["groups"]):                   # sofas and armchairs
    for dx,dy,f in ((-1.6,3.4,-90),(-4.6,0,0),(4.6,0,180)):
        if (i*3+int(dx))%4==1: continue
        c,s=math.cos(math.radians(w)),math.sin(math.radians(w)); guest("sit",who(),[S1_,S2_][(i+int(dy))%2],x+dx*c-dy*s,y+dx*s+dy*c,0,w+f)
for i,(x,y,w) in enumerate(HJ["seats"]):                    # bar stools: people stand at the bar
    if i%3==1: guest("stand",who(),["gestic_talk_neutral_02","idle_neutral_03","gestic_listen_neutral_01"][i//3%3],x,y,0,HJ["yaw"]+90)
bx,by=Q(520,1119); guest("stand","Male_Adult_02","idle_neutral_01",bx,by,0,HJ["yaw"]-90); bx,by=Q(590,1119); guest("stand","Business_Female_03","idle_neutral_01",bx,by,0,HJ["yaw"]-90)
for i in range(6):
    for j,py in enumerate((1170,1200)):
        x,y=Q(415+i*38,py)
        for k in ((0,2),(1,),(0,1,3),(),(2,3),(0,))[(i+j*2)%6]: a=math.radians(45+90*k); guest("sit",who(),[S1_,S2_][(i+k)%2],x+2.87*math.cos(a),y+2.87*math.sin(a),0,45+90*k+180)
for i,(x,y) in enumerate(HJ["tables"]):                     # a function in the ballroom: every other table taken
    if i%2: continue
    for k in ((0,1,3),(1,2,4,5),(0,3,4))[i//2%3]: a=math.radians(22+60*k); guest("sit",who(),[S1_,S2_][(i+k)%2],x+3.55*math.cos(a),y+3.55*math.sin(a),0,22+60*k+180)
guest("stand","Business_Male_02","gestic_talk_neutral_01",*Q(716,585),2.05,HJ["ball"]+180); guest("stand","Business_Male_01","cell_phone_talk_01",112,30,P,200)
for pts in ([(374,176),(372,250),(374,400),(364,520),(352,620),(362,700),(372,800),(386,930)],[(368,130),(366,330),(318,560),(330,640),(345,700),(330,790),(300,800)],[(380,430),(372,560),(362,660),(376,820),(400,955)]):      # guests on the way
    q=[hw(*Q(*p)) for p in pts]; HOTELWALK.append(q)
for i,(s,t) in enumerate(L.HOTEL_TABLES):
    for j in ((0,2),(1,),(0,1,3),(),(2,),(1,3),(0,),(2,3))[i]: a=45+90*j; r=math.radians(a+i*17); guest("sit",who(),["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"][(i+j)%2],s+2.75*math.cos(r),t+2.75*math.sin(r),P,a+i*17+180)
# upper floors (v0.7): seats come from blender/upper.py, standing people are invented scenery. Tower frame of layout.up()
def high(tw,fl,kind,a,anim,x,y,z,yaw): add(kind,a,anim,*L.up(tw,x,y),(L.DECK_TOP if fl=="roof" else L.FL[fl])+z,yaw+90*(tw-1))
OFF_M,OFF_F=SUIT_M,SUIT_F; nn=0
for tw,fl,x,y,z,yaw in json.load(open(R+"/export/seats.json")):
    nn+=1
    if fl==107 and tw==1 and nn%5==0: continue               # a few free chairs
    p=(OFF_M+OFF_F)[(nn*5)%8] if fl in(96,97,100) else who(); high(tw,abs(fl),"sit",p,["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"][nn%2],x,y,z,yaw)
T_="gestic_talk_neutral_02"; T2_="gestic_talk_neutral_01"; LN="gestic_listen_neutral_01"; I1="idle_neutral_01"; I3="idle_neutral_03"; PH="cell_phone_talk_01"
for tw,fl,a,an,x,y,z,yaw in [(1,107,"Business_Female_02",I1,-62,-12,2,180),(1,107,"Business_Male_03",I1,-70,-26,2,40),(1,107,"Business_Male_05",I1,26,83,2,-90),(1,107,"Business_Female_04",T_,-20,63,3.9,0),(1,107,"Male_Adult_07",LN,-80,-30,2,60),
  (1,107,"Business_Male_01",T_,27,-52,2,200),(1,107,"Female_Adult_13",LN,24.4,-53,2,20),(1,107,"Business_Male_02",I1,44,-81.6,2,-90),(1,107,"Business_Female_01",T2_,72,-52,2,-60),(1,107,"Male_Adult_03",LN,73.2,-54.4,2,120),
  (1,100,"Business_Male_02",T_,-70,46,0,30),(1,100,"Business_Female_03",LN,-67.6,47.4,0,210),(1,100,"Business_Male_05",PH,96,-60,0,0),(1,96,"Business_Female_01",T_,-20,82,0,90),(1,96,"Business_Male_01",LN,-20,84.6,0,-90),(2,97,"Business_Male_03",PH,0,64,0,90),(2,97,"Business_Male_05",T2_,0,-72,0,0),(2,97,"Business_Male_01",LN,2.6,-72,0,180),
  (2,107,"Business_Female_04",I1,-59,62.4,2,-90),(2,107,"Male_Adult_08",I1,-34,-46.2,2,-90) if False else (2,107,"Male_Adult_08",I3,-34,-51.5,2,90),(2,107,"Female_Adult_15",I3,-37,-54,2,80),(2,107,"Male_Adult_02",I3,6,-52,2,90),(2,107,"Female_Adult_05",I3,-46,67.2,2,90),(2,107,"Male_Adult_14",T2_,-32,67,2,90),(2,107,"Female_Adult_09",LN,-29.4,67,2,150)]: high(tw,fl,"stand",a,an,x,y,z,yaw)
for i,(x,y,a) in enumerate(((14,-60,20),(10,-84,80),(24,-96,10),(70,-94,-30),(82,-74,60),(76,-56,10),(92,-60,40),(92,-90,-20))):     # drinks at the tall tables of the bar
    for s_ in ((1,-1) if i%3!=2 else (1,)): w=a+90*s_; high(1,107,"stand",who(),["gestic_talk_neutral_02","gestic_listen_neutral_01","idle_neutral_03"][(i+s_)%3],x+2.4*math.cos(math.radians(w)),y+2.4*math.sin(math.radians(w)),2,w+180)
for x,y,yaw in ((-50,-94,-90),(-47,-94.2,-90),(16,-94,-90),(50,94,90),(53,94,80),(94,-50,0),(94,18,0),(94,-15.5,0),(-94,50,180),(-94,-18,180),(-94,14,170),(-22,94,95),(80,-94,-90)): high(2,107,"stand",who(),rnd.choice([I1,I3,I3]),x,y,2,yaw)     # at the rail above the windows
for x,y,yaw in ((-77,-81,-90),(-35,-81,-90),(-9,-81,-85),(35,-81,-90),(38,-80.6,-120),(81,-49,0),(81,21,0),(81,24,10),(81,63,0),(49,81,90),(7,81,90),(-21,81,90),(-23.5,80.6,60),(-81,63,180),(-81,7,180),(-81,-21,180),(76,-76,200),(74,-78,20)): high(2,"roof","stand",who(),rnd.choice([I1,I3,I3,PH]) if yaw%30 else I3,x,y,0,yaw)
# tower lobbies (v0.9): staff, queues and people crossing. Invented scenery. y mirrored for 2 WTC, whose desks stand on the other side
def ring(pts,it=5,d=1.6):                                      # closed smooth path through the points
    s=[]
    for p,q in zip(pts,pts[1:]+pts[:1]): k=max(1,int(math.dist(p,q)/d)); s+=[(p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k) for i in range(k)]
    for _ in range(it): s=[((s[i-1][0]+2*s[i][0]+s[(i+1)%len(s)][0])/4,(s[i-1][1]+2*s[i][1]+s[(i+1)%len(s)][1])/4) for i in range(len(s))]
    return s
def there_and_back(pts,h=1.5): 
    n=len(pts); off=[]
    for i,p in enumerate(pts): u,v=pts[max(0,i-1)],pts[min(n-1,i+1)]; l=math.dist(u,v); off.append((-(v[1]-u[1])/l*h,(v[0]-u[0])/l*h))
    return ring([(p[0]-o[0],p[1]-o[1]) for p,o in zip(pts,off)]+[(p[0]+o[0],p[1]+o[1]) for p,o in list(zip(pts,off))[::-1]],8)
for q in HOTELWALK: walker(who(),there_and_back(q,1.1),0)
LAN=json.load(open(R+"/export/lobby.json"))["lanes"]; EXC=[-65.5+(k+.5)*131/12 for k in range(12)]; SITS=["sit_chair_idle_neutral_01","sit_chair_idle_relaxed_01"]
def blockrects(m):                                             # what stands on the street level of a lobby, m=1 or -1
    r=[(-67.6,-42.6,67.6,-6.8),(-67.6,6.8 if False else -6.8,67.6,42.6)] if False else [(-68,-43,68,-23.2),(-68,-6.6,68,43),(73.6,-8,85.4,36.4)]
    v=[(-24,75.9,16,86),(-95,85,-49,95),(-65.5,64.8,-58.5,67.2),(54.5,64.8,61.5,67.2),(-41.5,90.8,-34.5,93.2),(26.5,90.8,33.5,93.2),(-23,63.8,9,71.2)]+[(x-2.1,s*68-.9,x+2.1,s*68+.9) for x in (-30,36) for s in (1,)]
    r+=[(a,min(m*b,m*d),c,max(m*b,m*d)) for a,b,c,d in v]+[(x-2.1,s*68-.9,x+2.1,s*68+.9) for x in (-30,36) for s in (1,-1)]+[(81.1,-26.2,82.9,-21.8),(-71.9,11.9,-70.1,16.1)]
    r+=[(g+(i-4)*3.7-.5,min(s*54.9,s*59.7),g+(i-4)*3.7+.5,max(s*54.9,s*59.7)) for g in (-42,0,42) for i in range(9) for s in (1,-1)]+[(a,min(s*57,s*57.6),b,max(s*57,s*57.6)) for a,b in ((-26.9,-15.1),(15.1,26.9),(-67.2,-57.1),(57.1,67.2)) for s in (1,-1)]
    return r+[(-95.4,y-2.8,-89.8,y+2.8) for y in (-62,-48,48,62)]+[(-90,y-1,-88,y+1) for y in (-40,40)]+[(89,-35,91,-33)]
def clear(q,rects,m=.75,name=""):
    bad=[(round(x,1),round(y,1)) for x,y in q if any(a-m<x<c+m and b-m<y<d+m for a,b,c,d in rects) or max(abs(x),abs(y))>W-2.5]
    if bad: print("LOBBY PATH BLOCKED",name,bad[:4])
    return q
for tw in (1,2):
    m=1 if tw==1 else -1; at=lambda x,y:L.up(tw,x,y); yw=90*(tw-1); RC=blockrects(m)
    def lp(kind,a,anim,x,y,z,yaw): add(kind,a,anim,*at(x,y),z,yaw+yw)
    for i in range(5): lp("sit",SUIT_M[i%4] if i%2 else SUIT_F[i%4],SITS[i%2],-4+(-19+38*(i+.5)/5)*m,m*(78+3.1),0,-90*m)
    for i in (0,2,4): lp("sit",SUIT_M[(i+tw)%4],SITS[i%2],-72+(-22+44*(i+.5)/5)*m,m*(87+3.1),0,-90*m)
    for i in (0,1,3,4): lp("stand",who(),["gestic_talk_neutral_01","idle_neutral_03","gestic_listen_neutral_01"][i%3],-4+(-19+38*(i+.5)/5),m*74.9,0,90*m)
    for i,(x,y) in enumerate(((-18,66),(-13,66.1),(-7,65.9),(-1,66),(4,66.1),(2,69),(-4,69.1),(-10,68.9))): 
        if (i+tw)%4: lp("stand",who(),["idle_neutral_03","idle_neutral_01","cell_phone_talk_01","idle_neutral_03"][i%4],x,m*y,0,(0 if y<67 else 180)+rnd.uniform(-14,14))
    for k,(sd,n) in enumerate(((1,3),(1,1),(1,2),(1,2),(-1,2),(-1,3),(-1,1),(-1,2))):      # waiting at the lifts
        cx=EXC[(k*5+tw*2+1)%12]
        for j in range(n): lp("stand",who(),["idle_neutral_03","gestic_talk_relaxed_01","gestic_listen_neutral_01","idle_neutral_01"][(k+j)%4],cx+(2.9 if j==0 else -2.9 if j==1 else 3.6),sd*(47.9+.9*j+(1.6 if j==2 else 0)),0,-90*sd+(0 if n==1 else (28,-28,10)[j]))
    for x,s in ((-14.6,1),(14.6,1),(-14.6,-1),(14.6,-1)): lp("stand",("Business_Male_01","Business_Male_05")[x>0],"idle_neutral_01",x*1.45,s*61.2,0,90*s)
    for x,y,a,an in ((-80,20,0,"cell_phone_talk_01"),(-79,-52,30,"gestic_talk_neutral_02"),(-77.4,-50.6,210,"gestic_listen_neutral_01"),(80,56,100,"idle_neutral_03"),(96.4,-63,0,"cell_phone_talk_01"),(96.4,-56.8,0,"cell_phone_talk_01"),(81.4,-19.5,-90,"idle_neutral_03")): lp("stand",who(),an,x,y,0,a)
    for i,(x,s) in enumerate(((-24,1),(8,1),(24,-1),(-8,-1))): lp("sit",who(),SITS[i%2],x+(1.4 if i%2 else -1.4),s*88-s*.2,P,-90*s)
    for x,y,a,an in ((84.5,-20,200,"gestic_talk_neutral_01"),(82.6,-20.8,20,"gestic_listen_neutral_01"),(72.4,12,180,"idle_neutral_03"),(90,52,150,"cell_phone_talk_01"),(60,83,-100,"idle_neutral_03"),(-55,-84,95,"idle_neutral_03"),(-57.5,-84,80,"gestic_talk_relaxed_01"),(-80,30,0,"idle_neutral_01"),(86,-60,60,"idle_neutral_03")): lp("stand",who(),an,x,y,P,a)
    go=lambda q,z,n: walker(who(),[at(*p) for p in clear(q,RC if z==0 else [(-68,-43,68,43),(73.6,-8.4,85.4,36.4)],.75,n)],z)
    for i,(a,b,sd,x0) in enumerate(((2,4,1,-1),(5,7,1,-1),(1,3,-1,-1),(4,6,-1,-1),(18,20,1,1),(21,23,1,1),(17,19,-1,1),(20,22,-1,1),(9,12,-1,1),(10,14,1,1))):     # street or Concourse doors, a lane, the lift front, another lane, back
        la,lb=LAN[a],LAN[b]; o=2.2*(i%3); yy=61.35 if i>7 else 62.1+.3*(i%3)
        if x0<0: q=[(-97,-6-o),(-86,8+sd*8),(-78,sd*48),(-68,sd*(yy+.6)),(la,sd*yy),(la,sd*56),(la,sd*52),(lb,sd*52),(lb,sd*56),(lb,sd*yy),(-66,sd*(yy+1.3)),(-81.5,sd*50),(-88,sd*22),(-97,4+o)]
        else: q=[(98,sd*(46+o)),(82,sd*49),(70,sd*(yy+.3)),(lb,sd*yy),(lb,sd*56),(lb,sd*52),(la,sd*52),(la,sd*56),(la,sd*yy)]+([(40 if False else (la+lb)/2,sd*61.0)] if False else [])+[(62,sd*(yy+.2)),(80,sd*54),(98,sd*(52+o))]
        go(ring(q,5),0,f"lift loop {i} tower {tw}")
    for k,y in enumerate((-12.5,-17.2)): go(there_and_back([(-98,y),(-70,y),(0,y),(70,y),(95,y-4*k)],1.1),0,"hall")
    for i,q in enumerate(([(98,15),(91,30),(89,42),(80,53),(77.5,80),(40,93.4),(5,98)],[(98,-15),(89.5,-32),(78,-48),(78,-82),(38,-93.4),(-5,-98)],[(-5,98),(-40,93.4),(-78,82),(-80,48),(-82,0),(-80,-48),(-78,-82),(-38,-93.4),(-15,-98)],[(98,5),(89.5,-10),(89.5,-30),(79.5,-46),(79.5,-78)],[(98,25),(90,40),(79,47),(71,41),(71,20),(71,-20),(71,-41),(79,-47),(90,-40),(98,-25)])): go(there_and_back(q,1.3 if i!=4 else .9),P,f"mezzanine {i}")
def liftdata():
    C=json.load(open(R+"/export/cabs.json")); ST={1:[("L","Lobby"),("96","Private offices"),("100","Open-plan offices"),("106","Banquet rooms"),("107","Windows on the World")],2:[("L","Lobby"),("97","Trading floor"),("107","Top of the World"),("R","Rooftop deck")],4:[("L","Lobby"),("8","Trading floor")]}
    return [dict(name=f"{t} World Trade Center",stops=[dict(b=b,n=n) for b,n in ST[t]],cabs=[[c["s"],*[round(v,3) for v in c["p"]],c["yaw"]] for c in C if c["t"]==t]) for t in (1,2,4)]
# who may say what: the place decides which spoken lines fit (voices by WTC Helper, computer voices)
def talkplace(o):
    x,y,z=o["x"]/FT,o["y"]/FT,o["z"]
    for tw,c in ((1,L.T1),(2,L.T2)):
        if max(abs(x-c[0]),abs(y-c[1]))<104.5:
            if z>403: return "roof"
            if z>390: return "deck" if tw==2 else "bar" if z>397 and o["y"]<37.6 and o["x"]>-42.2 else "windows"
            if z>100: return "trading" if tw==2 else "office"
            u,v=(x-c[0],y-c[1]) if tw==1 else (y-c[1],-(x-c[0]))
            return "lobby_desk" if o["k"]=="sit" and z<2 and 76<abs(v)<92 else "lobby"
    q=(x-w0[0],y-w0[1]); s,t=q[0]*hu[0]+q[1]*hu[1]-L.HOTEL_IN,-q[0]*hu[1]+q[1]*hu[0]
    if -8<s<205 and -8<t<105: return "hotel"
    return "vendor" if "idle_neutral_01" in o["anim"] and any(math.dist((x,y),c[:2])<3.4 for c in L.CARTS+L.STALLS) else "plaza"
import collections
for w_ in "456":                                               # WTC Helper's people in the rooms of 4, 5 and 6 WTC
    _f=f"{R}/../helper/ready/wtc{w_}-v2/people.json"; _p=json.load(open(_f if os.path.exists(_f) else _f.replace("-v2","-v1"))); _e=[o for o in _p.get("extra",[]) if o["k"]!="walk"]; _e=_e[::max(1,len(_e)//28)][:28]      # a fuller house: 28 more in every building
    for o in _p["people"]+_e: out.append({**{k:v for k,v in o.items() if k not in ("role","building","floor","room")},"say":"wtc"+w_})
for o in out:
    if "say" in o: 
        if o["k"]=="walk": del o["say"]
        continue
    if o["k"]!="walk": o["say"]=talkplace(o)
print("voices",dict(collections.Counter(o.get("say") for o in out)))
json.dump(dict(lifts=liftdata(),people=out,speakers=[[round(x*FT,2),round(y*FT,2),round((P+z)*FT,2)] for x,y,z in L.speakers()],fountain=[round(fx*FT,3),round(fy*FT,3),round((P+2)*FT,2)],players=SUIT_M+SUIT_F,start=[330*FT,60*FT,P*FT,192]),open(R+"/export/crowd.json","w"))
c={k:sum(o["k"]==k for o in out) for k in("sit","stand","walk")}; print("people",len(out),c,"tries",tries,"models",len({o['a'] for o in out}))
if "--map" in sys.argv:
    import cv2,numpy as np; im=np.full((1000,1400,3),255,np.uint8); T=lambda p:(int((p[0]+60)*2.1),int(960-(p[1]+130)*2.1))
    for b in BL+[[(c[0]+sx*W,c[1]+sy*W) for sx,sy in((1,1),(1,-1),(-1,-1),(-1,1))] for c in(L.T1,L.T2)]: cv2.fillPoly(im,[np.array([T(p) for p in b])],(190,190,190))
    for o in OB: cv2.circle(im,T(o[:2]),int(o[2]*2.1),(150,200,150),-1)
    for o in out:
        if "path" in o: cv2.polylines(im,[np.array([T((x/FT,y/FT)) for x,y in o["path"]])],True,(255,120,60),1)
        else: cv2.circle(im,T((o["x"]/FT,o["y"]/FT)),4,(0,0,220) if o["k"]=="stand" else (0,140,255),-1)
    cv2.imwrite(sys.argv[-1],im)
