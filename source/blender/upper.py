# Upper floors (v0.7). Tower frame of layout.up(): x along the core, z from the slab of the floor.
# From the 1967-75 architectural sheets (studied, not shipped): column grid, core walls, shafts, stairs, lift banks (A-A-153, 164, 166), floor heights and the raised 107th floor (A-A-180), roof (A-A-176).
# From dated photos: deck interior 1/2001 and roof platform 3/1998, 12/1998, 1999; Windows on the World dining room and bar 1996.
# ESTIMATES: furniture and every office layout, extent of the rooms on 107 after the 1996 and 1997 rebuilds, tier heights, sizes of bar, buffet, food court, shops; the core of 2 WTC is the 1 WTC core turned 90 deg.
import math, json
RU=random.Random(107); ru=lambda:(RU.random(),RU.random(),RU.random())
def clipc(P,K=2*W-L.T_CHAMFER-1.2):                          # keep a floor or ceiling inside the cut corners of the tower
    for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
        Q=[]; d=lambda p:sx*p[0]+sy*p[1]-K
        for p,q in zip(P,P[1:]+P[:1]):
            a,c=d(p),d(q)
            if a<=0: Q.append(p)
            if a*c<0: t=a/(a-c); Q.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        P=Q
    return P
def octo(h,c): return [(h-c,-h),(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c),(-h,-h+c),(-h+c,-h)]
def put(b,x,y,z,yaw,parts):                                  # boxes given in a local frame, turned by yaw; free edges are rounded off
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); T=lambda p:(x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c,z+p[2])
    for q in parts:
        x0,y0,z0,x1,y1,z1,mt=q[:7]; sk=q[7] if len(q)>7 else "B"; x0,x1=min(x0,x1),max(x0,x1); y0,y1=min(y0,y1),max(y0,y1); r=min(.045,.22*min(x1-x0,y1-y0,z1-z0)); r=0 if len(sk)>2 else r
        t=0 if "T" in sk else r; o=0 if "B" in sk else r; e=lambda k:[(x0+k,y0),(x1-k,y0),(x1,y0+k),(x1,y1-k),(x1-k,y1),(x0+k,y1),(x0,y1-k),(x0,y0+k)] if k else [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        if not r:
            P=e(0)
            for k,n in enumerate("SENW"):
                if n not in sk: u,v=P[k],P[(k+1)%4]; b.poly([T((*u,z0)),T((*v,z0)),T((*v,z1)),T((*u,z1))],mt)
            if "T" not in sk: b.poly([T((*p,z1)) for p in P],mt)
            if "B" not in sk: b.poly([T((*p,z0)) for p in P[::-1]],mt)
            continue
        P=e(r); n=len(P); ins=lambda p,k:(min(max(p[0],x0+k),x1-k),min(max(p[1],y0+k),y1-k))
        for k in range(n): u,v=P[k],P[(k+1)%n]; b.poly([T((*u,z0+o)),T((*v,z0+o)),T((*v,z1-t)),T((*u,z1-t))],mt)
        for lv,zz,sg in ((t,z1,1),(o,z0,-1)):
            if ("T" if sg>0 else "B") in sk: continue
            I=[ins(p,r) for p in P]; zr=zz-sg*r
            for k in range(n):
                u,v,i0,i1=P[k],P[(k+1)%n],I[k],I[(k+1)%n]; w=[T((*u,zr)),T((*v,zr)),T((*i1,zz)),T((*i0,zz))]; w=w[:3] if i0==i1 else w; b.poly(w if sg>0 else w[::-1],mt)
            J=[I[0],I[1],I[3],I[5]]; J=[(x0+r,y0+r),(x1-r,y0+r),(x1-r,y1-r),(x0+r,y1-r)]; b.poly([T((*p,zz)) for p in (J if sg>0 else J[::-1])],mt)
def bar3(b,p,q,w,mt,h=None):                                # bar between two points: round, or square when h says so
    p,q=Vector(p),Vector(q); d=q-p
    if d.length<1e-4: return
    d.normalize(); s=d.cross(Vector((0,0,1))); s=Vector((1,0,0)) if s.length<1e-3 else s.normalized(); u=s.cross(d)
    if h or w>.45:
        h=h or w; c=[s*w/2*i+u*h/2*j for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4): a_,e_=c[k],c[(k+1)%4]; b.poly([tuple(p+a_),tuple(p+e_),tuple(q+e_),tuple(q+a_)][::-1],mt)
        return
    n=5 if w<.06 else 6 if w<.12 else 8 if w<.25 else 12; c=[s*math.cos(2*math.pi*k/n)+u*math.sin(2*math.pi*k/n) for k in range(n)]; r=w/2
    for k in range(n): a_,e_=c[k],c[(k+1)%n]; b.poly([tuple(q+a_*r),tuple(q+e_*r),tuple(p+e_*r),tuple(p+a_*r)],mt,[tuple(a_),tuple(e_),tuple(e_),tuple(a_)])
    if w>.1: b.poly([tuple(q+a_*r) for a_ in c[::-1]],mt); b.poly([tuple(p+a_*r) for a_ in c],mt)
def sign(b,s_,x,y,z,size,mt,face):
    t=B(); text(t,s_,0,0,0,size,mt); a=math.radians(face+90); c,s=math.cos(a),math.sin(a)
    for i in range(0,len(t.f),2): b.poly([(x+t.v[k][0]*c-t.v[k][1]*s,y+t.v[k][0]*s+t.v[k][1]*c,z+t.v[k][2]) for k in t.f[i]],mt)
def door_(b,x0,y0,x1,y1,z=0,h=7.5,mt="BrushedSteel",two=True):  # two leaves in a dark frame, standing just proud of a wall
    ax=abs(x1-x0)>abs(y1-y0); f=.3; g=.06
    if ax: b.box(x0-f,y0-g,z,x1+f,y1+g,z+h+f,"DarkMetal","B"); m_=(x0+x1)/2; [b.box(a+.03,y0-g-.03,z+.03,c-.03,y1+g+.03,z+h,mt,"B") for a,c in (((x0,m_),(m_,x1)) if two else ((x0,x1),))]
    else: b.box(x0-g,y0-f,z,x1+g,y1+f,z+h+f,"DarkMetal","B"); m_=(y0+y1)/2; [b.box(x0-g-.03,a+.03,z+.03,x1+g+.03,c-.03,z+h,mt,"B") for a,c in (((y0,m_),(m_,y1)) if two else ((y0,y1),))]
def side(r):                                                 # wall r (0 south, 1 east, 2 north, 3 west): along x, y feet inward from the column line
    a=math.radians(90*r); c,s=round(math.cos(a)),round(math.sin(a)); t=lambda x,y:(W*s+x*c-y*s,-W*c+x*s+y*c)
    return t,lambda b,x0,y0,z0,x1,y1,z1,mt,sk="B":b.box(*t(x0,y0),z0,*t(x1,y1),z1,mt,sk)
def windows(b,zc,wide):                                      # inner finish of the outer wall
    cw=CW; mt="WhiteMetal" if wide else "OfficeWall"
    for r in range(4):
        t,bx=side(r); L_=XC[-1]+cw
        for x in XC: bx(b,x-cw,.36,0,x+cw,1.25 if wide else 1.05,zc,mt,"TBS" if r==0 else "TB")
        if wide: bx(b,-L_,.36,14.25,L_,1.3,zc,mt,"T"); bx(b,-L_,.36,0,L_,1.6,1.1,mt)
        else: bx(b,-L_,.4,0,L_,1.75,1.12,"OfficeWall"); bx(b,-L_,.55,1.121,L_,1.6,1.14,"Louvre")
        p,q=t(L_-.1,1.0),t(W-1.0,W-L_+.1) if False else t(W-1.0,L.T_CHAMFER+.3); b.poly([(*q,0),(*p,0),(*p,zc),(*q,zc)],mt)
# ---------- core of floors 96 to 100, sheet A-A-153
def C153(px,py): return ((px-1000.7)/11.62,(578.5-py)/11.74)
S153=[(551,75,953,400),(1038,75,1382,400),(526,493,613,852),(750,493,835,858),(835,493,955,1028),(611,858,835,1028),(611,1028,957,1080),(1040,493,1254,1028),(1252,493,1470,850),(1040,1028,1300,1080),
      (212,77,267,132),(213,1030,272,1080),(1720,70,1778,125),(1722,1027,1783,1078)]+[(x-12,y-12,x+12,y+12) for x,y in ((456,89),(219,279),(453,279),(219,523),(219,645),(221,881),(453,881),(459,1070),(1531,86),(1537,276),(1773,276),(1774,518),(1775,640),(1528,877),(1774,877),(1536,1066))]
def core153(b,zc):
    cy=[C153(0,py)[1] for py in (555,673,795)]
    for i_,(a_,c_,d_,e_) in enumerate(S153):
        x0,y1=C153(a_,c_); x1,y0=C153(d_,e_); lf={2:"E",3:"W"}.get(i_,""); b.box(x0,y0,0,x1,y1,zc,"OfficeWall","TB"+lf)
        if lf: cabwall(b,"y",x1 if lf=="E" else x0,y0,y1,0,zc,"OfficeWall",1 if lf=="E" else -1,cy)       # the six lifts of this zone
        else: b.box(x0-.03,y0-.03,0,x1+.03,y1+.03,.33,"DarkMetal","TB")
    for px,py,ax in ((590,400,0),(780,400,0),(1335,400,0),(1100,493,0),(1310,493,0),(1040,830,1),(955,760,1),(953,180,1),(1038,185,1)): x,y=C153(px,py); door_(b,*((x-1.5,y-.02,x+1.5,y+.02) if not ax else (x-.02,y-1.5,x+.02,y+1.5)),0,7,"HotelDoor",False)
b=B(); b.cap(octo(W-.36,7),.02,"OfficeCarpet"); b.cap(octo(W-.36,7),8.6,"OfficeCeiling",False); windows(b,8.6,False); core153(b,8.6); x0,y1=C153(613,493); x1,y0=C153(750,858); b.box(x0,y0,.02,x1,y1,.05,"LobbyFloor","B"); b.out("SM_Up_Office"); hqout("SM_Up_Office")
# ---------- furniture
SIT=[]                                                       # seats that people may take: tower, x, y, z, facing
def ochair(b,x,y,z,yaw,mt="FabricTeal"):
    if hq({"FabricTeal":"task_chair_teal","FabricBlue":"task_chair_blue","Cubicle":"task_chair_grey"}.get(mt,"exec_chair_black"),x,y,z,yaw): return
    put(b,x,y,z,yaw,[(-.8,-.8,1.45,.8,.8,1.7,mt),(-.95,-.75,1.9,-.75,.75,3.2,mt),(-.9,-.12,1.5,-.75,.12,2,"DarkMetal"),(-.1,-.1,.3,.1,.1,1.45,"DarkMetal"),(-1,-.1,.1,1,.1,.3,"DarkMetal"),(-.1,-1,.1,.1,1,.3,"DarkMetal")])
def crt(b,x,y,z,yaw,on=None):                                # tube monitor of the time, facing its user
    on=RU.random()<.7 if on is None else on
    if hq("computer_"+(RH.choice(("sheet","sheet","memo","term")) if on else "dark"),x,y,z,yaw,True): return
    put(b,x,y,z,yaw,[(-1.05,-.62,.22,.25,.62,1.32,"Putty"),(-.75,-.45,0,.05,.45,.22,"Putty"),(.25,-.62,.22,.3,.62,1.32,"Putty")]); b.col=ru(); put(b,x,y,z,yaw,[(.3,-.5,.34,.31,.5,1.2,"ScreenGlow" if on else "PianoBlack","SNWTB")]); put(b,x,y,z,yaw,[(.6,-.7,0,1.1,.7,.08,"Putty")])
def desk(b,x,y,z,yaw,w=5.,d=2.5,mt="OfficeLaminate"):
    if hq("exec_desk" if mt=="HotelWood" else "steel_desk_"+RH.choice(("grey","beige")),x,y,z,yaw+180):
        T=lambda u,v:loc(x,y,yaw+180,u,v); e=mt=="HotelWood"; k=1 if e else .8
        hq("desk_phone",*T(.35,-2.1*k),z+2.47,yaw+180+12,True); hq(RH.choice(("paper_stack","papers_loose","folders")),*T(.3,.05),z+2.47,yaw+180+RH.uniform(-9,9),True) if e else None; hq("desk_lamp",*T(-.75,-2.3),z+2.47,yaw+200,True) if e else hq("paper_tray",*T(-.5,-1.6),z+2.47,yaw+180,True); return
    put(b,x,y,z,yaw,[(-d/2,-w/2,2.35,d/2,w/2,2.47,mt,""),(-d/2+.1,-w/2+.05,0,d/2-.1,-w/2+.15,2.35,"Putty"),(-d/2+.1,w/2-1.4,0,d/2-.1,w/2-.05,2.35,"Putty")])
def cabinet(b,x,y,z,yaw,n=3,h=4.4):
    if HQI:
        if n==5: hq("lateral_row3",x,y,z,yaw); return
        k=RH.choice(("beige","grey","beige"))
        for i in range(n): hq("file_cabinet_"+k,*loc(x,y,yaw,0,(i-(n-1)/2)*1.29),z,yaw)
        return
    put(b,x,y,z,yaw,[(-.75,-1.5*n/2,0,.75,1.5*n/2,h,"Putty")]+[(.75,-1.5*n/2+1.5*i+.06,h*j/4+.05,.78,-1.5*n/2+1.5*i+1.44,h*(j+1)/4-.05,"PuttyDark","TBW") for i in range(n) for j in range(4)])
def cube(b,x,y,yaw):                                         # one 6 x 6 ft cubicle, back wall at -3
    if hq("cubicle",x,y,0,yaw):
        T=lambda u,v:loc(x,y,yaw,u,v); crt(b,*T(-1.65,.55),2.44,yaw+RH.uniform(-8,8)); q=T(1.0+RH.uniform(-.2,.5),.5); ochair(b,*q,0,yaw+180+RH.uniform(-35,35),RH.choice(("FabricTeal","FabricTeal","Cubicle"))); return q
    b.col=ru(); put(b,x,y,0,yaw,[(-3,-3,0,-2.85,3,5.2,"Cubicle"),(-3,-3,0,2,-2.88,5.2,"Cubicle"),(-2.85,-2.9,2.35,-.6,2.95,2.47,"OfficeLaminate",""),(-.6,-2.9,2.35,1.6,-.9,2.47,"OfficeLaminate",""),(-2.6,1.4,0,-.8,2.8,2.35,"Putty"),(-2.85,-2.4,3.9,-1.9,2.4,5,"Cubicle","")])
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); t=lambda u,v:(x+u*c-v*s,y+u*s+v*c); crt(b,*t(-1.6,-.3),2.47,yaw); q=t(.7+RU.uniform(-.2,.5),.5); ochair(b,*q,0,yaw+180+RU.uniform(-25,25)); return q
def solidwall(b,x0,y0,x1,y1,z1=8.6,mt="OfficeWall"): b.box(min(x0,x1)-(.2 if x0==x1 else 0),min(y0,y1)-(.2 if y0==y1 else 0),0,max(x0,x1)+(.2 if x0==x1 else 0),max(y0,y1)+(.2 if y0==y1 else 0),z1,mt,"TB"); ex,ey=(.225 if x0==x1 else .01),(.225 if y0==y1 else .01); b.box(min(x0,x1)-ex,min(y0,y1)-ey,0,max(x0,x1)+ex,max(y0,y1)+ey,.34,"DarkMetal","B")
def pict(b,x,y,z,yaw,w,h,mt,fr="BlackWood",d=.09,f=.12):      # framed picture or board: back at the wall point x, y, facing yaw, centre at z
    T=lambda u,v,k:(*loc(x,y,yaw,u,v),z+k); F=lambda P,m,uv=None:b.poly(P,m,None,uv); a,c=w/2,h/2; A,C=a+f,c+f
    F([T(d*.7,-a,-c),T(d*.7,a,-c),T(d*.7,a,c),T(d*.7,-a,c)],mt,((0,0),(1,0),(1,1),(0,1)))
    q=[(-A,-C,-a,-c),(A,-C,a,-c),(A,C,a,c),(-A,C,-a,c)]
    for i in range(4): o,n=q[i],q[(i+1)%4]; F([T(d,o[0],o[1]),T(d,n[0],n[1]),T(d,n[2],n[3]),T(d,o[2],o[3])],fr); F([T(0,o[0],o[1]),T(0,n[0],n[1]),T(d,n[0],n[1]),T(d,o[0],o[1])],fr); F([T(d,o[2],o[3]),T(d,n[2],n[3]),T(d*.7,n[2],n[3]),T(d*.7,o[2],o[3])],fr)
def prints(b,L_):                                            # a row of prints: x, y, facing, number
    for x,y,yaw,k in L_: pict(b,x,y,5.1,yaw,3.2,2.4,f"G_OwnPrint{k%6}",("BlackWood","Chrome")[k%2])
def glasswall(b,x0,y0,x1,y1,z1=8.6):
    b.poly([(x0,y0,.3),(x1,y1,.3),(x1,y1,z1-.3),(x0,y0,z1-.3)],"ShopGlass"); n=max(1,round(math.dist((x0,y0),(x1,y1))/4))
    for z in (.15,z1-.15): bar3(b,(x0,y0,z),(x1,y1,z),.3,"DarkMetal")
    for i in range(n+1): bar3(b,(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,0),(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,z1),.18,"DarkMetal")
def meeting(b,x,y,yaw,n,z=0):
    ln=n*2.6+2; put(b,x,y,z,yaw,[(-ln/2,-2.2,2.35,ln/2,2.2,2.5,"HotelWood",""),(-ln/2+1.5,-.6,0,ln/2-1.5,.6,2.35,"HotelDoor")]); c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); hq("desk_phone",x,y,z+2.5,yaw,True); [hq(RH.choice(("papers_loose","folders","paper_stack")),*loc(x,y,yaw,(i-(n-1)/2)*2.6,RH.choice((-1,1))*1.45),z+2.5,yaw+RH.uniform(60,120),True) for i in range(n) if RH.random()<.45]
    for i in range(n):
        for v in (-1,1): u=(i-(n-1)/2)*2.6; ochair(b,x+u*c-v*3.1*s,y+u*s+v*3.1*c,z,yaw-90*v,"FabricBlue")
def plant(b,x,y,z=0): b.lathe([(.75,z),(1,z+1.5),(.85,z+1.5),(0,z+1.35)],14,"PlanterStone",x,y); PLANTS.append((x,y,z+1.3))
PLANTS=[]
# floor 100 of 1 WTC: open plan with cubicles
b=B()
for s in (1,-1):
    for yc in (56,73,90):
        PT,NI=(7.1,12) if HQI else (6.05,14)
        for i in range(-NI,NI+1):
            if i in (0,-NI//2,NI//2) or (s<0 and yc>80 and i>NI//2): continue
            for f in (1,-1):
                if s<0 and RU.random()<.12: continue
                x,y=i*PT,s*(yc+f*(3.12 if HQI else 3)); q=cube(b,x,y,-90 if False else (90 if f>0 else 270)); 
                if s>0 and yc==90 and f>0 and i%4==1: SIT.append((1,100,*q,0,270 if f>0 else 90))
solidwall(b,-101,20,-80,20); solidwall(b,-101,-20,-80,-20); glasswall(b,-80,20,-80,3.5); glasswall(b,-80,-3.5,-80,-20); meeting(b,-90.5,0,90,9)
for y in (-30,-18,-6,6,18,30): cabinet(b,71.6,y,0,0,5) if y not in(6,) else None
for y in (-28,0,28): meeting(b,92,y,90,3)
pict(b,-90.5,19.8,4.9,-90,7,4.2,"G_OwnWhiteboard","BrushedSteel"); prints(b,[(-90.5,-19.8,90,0),(-86,20.2,90,3),(-95,20.2,90,1),(-90,-20.2,-90,2),(-30,42.95,90,4),(-13,42.95,90,2),(26,42.95,90,1)]); pict(b,11,42.95,5,90,6,4,"G_OwnCork","HotelWood"); pict(b,-22,-42.8,5,-90,4,4,"G_OwnMap"); pict(b,14,-42.8,5,-90,6,4,"G_OwnCork","HotelWood")
for x,y,yaw in ((-36,46,-90),(36,-46,90)): hp("copier",x,y,0,yaw)
for x,y in ((-76,8),(-76,-8),(40,46),(-40,-46)): hp("potted_plant_01",x,y,0,x*7)
for x,y in ((-32,45.5),(32,-45.5),(68,-10),(68,10)): hp("bin",x,y,0,0)
for x,y in ((80,-40),(80,40),(-76,-40),(-76,40),(98,98-6),(-93,-92)): plant(b,x,y)
sign(b,"100",*C153(690,858)[:1],C153(690,858)[1]+.1,5.4,1.2,"DarkMetal",90); b.out("SM_Up_Fit100"); hqout("SM_Up_Fit100")
# floor 96 of 1 WTC: private offices along the windows
b=B(); D0=86.5; MW=40/3
for s in (1,-1):
    e=lambda y:s*y; xs_=[-93.33+MW*i for i in range(15)]
    for i,x in enumerate(xs_):
        solidwall(b,x,e(D0),x,e(101.8))
        if i==14: break
        solidwall(b,x,e(D0),x+4.6,e(D0)); solidwall(b,x+7.8,e(D0),x+8.6,e(D0)); glasswall(b,x+8.6,e(D0),x+MW,e(D0)); b.box(x+4.6,min(e(D0-.15),e(D0+.15)),7.1,x+7.8,max(e(D0-.15),e(D0+.15)),8.6,"OfficeWall","T")
        put(b,x+4.75,e(D0+1.6),0,90*s,[(-1.55,-.07,0,1.5,.07,7,"HotelDoor")])         # the door stands open
        cx,cy=x+MW/2+1,e(95); desk(b,cx,cy,0,-90*s,6.5,3,"HotelWood"); crt(b,cx+(1.35 if HQI else 2.1),cy,2.47,90*s); q=(cx,e(98)); ochair(b,*q,0,-90*s,"PianoBlack"); ochair(b,cx-1.7,e(91.4),0,90*s,"FabricBlue"); ochair(b,cx+1.7,e(91.4),0,90*s,"FabricBlue"); cabinet(b,x+1.2,e(94),0,0,3,5.5)
        prints(b,[(x+MW-.2,e(94.5),180,i+(s>0)*2)]); hp("potted_plant_0"+"12"[i%2],x+MW-2.1,e(99.6),0,i*50); b.box(x+4.0,e(D0-.2),4.9,x+4.45,e(D0-.23),5.15,"BrushedSteel","")
        if i%3==1: prints(b,[(x+2.1,e(D0-.2),-90*s,i+1)])
        for q_ in (-.12,.12): bar3(b,(*loc(x+4.75,e(D0+1.6),90*s,1.2,q_),3.2),(*loc(x+4.75,e(D0+1.6),90*s,.85,q_),3.2),.07,"Chrome")
        if i%4==1: SIT.append((1,96,*q,0,-90*s))
    for i in range(-6,7):
        x=i*13.33
        if abs(x)<6: continue
        desk(b,x,e(72),0,-90*s,6,2.6); put(b,x,e(70.4),0,-90*s,[(-.1,-3,0,.1,3,3.6,"Cubicle")]); crt(b,x+(.8 if HQI else 1.5),e(72.2),2.47,90*s); ochair(b,x,e(75),0,-90*s)
        cabinet(b,x,e(55),0,90,6,4.4)
for s in (1,-1):
    for y0,y1 in ((-40,-14),(14,40)): solidwall(b,s*82,y0,s*82,y0+9); glasswall(b,s*82,y0+12.5,s*82,y1); solidwall(b,s*82,y0,s*101.8,y0); solidwall(b,s*82,y1,s*101.8,y1); meeting(b,s*92,(y0+y1)/2,90,5); pict(b,s*92,y1-.2,4.9,-90,7,4.2,"G_OwnWhiteboard","BrushedSteel"); prints(b,[(s*92,y0+.2,90,(0 if y0<0 else 3)+(s>0))])
prints(b,[(-30,42.95,90,1),(-13,42.95,90,0),(26,42.95,90,2),(-22,-42.8,-90,5)]); pict(b,11,42.95,5,90,6,4,"G_OwnCork","HotelWood"); pict(b,14,-42.8,5,-90,4,4,"G_OwnMap")
for x,y,yaw in ((-46.6,55,90),(46.6,-55,-90)): hp("copier",x,y,0,yaw)
for x,y in ((-6,45),(6,-45),(33,55),(-33,-55)): hp("bin",x,y,0,0)
for x,y in ((60,46),(-60,46),(60,-46),(-60,-46),(78,0),(-78,0)): plant(b,x,y)
sign(b,"96",C153(690,858)[0],C153(690,858)[1]+.1,5.4,1.2,"DarkMetal",90); b.out("SM_Up_Fit96"); hqout("SM_Up_Fit96")
# floor 97 of 2 WTC: trading floor
b=B()
for s in (1,-1):
    for yc in (57,72,87):
        for a_,c_ in ((-88,-6),(6,88)):
            b.box(a_,s*yc-2.9,2.35,c_,s*yc+2.9,2.5,"OfficeLaminate",""); b.box(a_+.3,s*yc-.2,0,c_-.3,s*yc+.2,3.9,"PuttyDark","B")
            n=int((c_-a_)/5.4)
            for i in range(n):
                x=a_+(i+.5)*(c_-a_)/n
                for f in (1,-1):
                    b.col=ru(); q=(x+RU.uniform(-.4,.4),s*yc+f*4.4)
                    if s>0 and i%3==1 and yc>60: SIT.append((2,97,x,s*yc+f*4.4,0,-90*f))
                    if hq("trade_computers",x-.95,s*yc+f*1.45,2.5,90*f,True):
                        hq("computer_"+RH.choice(("trade","term","sheet","trade")),x+.95,s*yc+f*1.45,2.5,90*f-6*f,True); ochair(b,*q,0,-90*f+RH.uniform(-30,30),"Cubicle"); k_=RH.random()
                        if i%2: hq("dealer_turret",x+2.65,s*yc+f*1.7,2.5,90*f,True)
                        elif k_<.75: hq(("paper_stack","papers_loose","folders")[int(k_*4)],x+2.6,s*yc+f*1.9,2.5,90*f+RH.uniform(-20,20),True)
                        continue
                    for dx in (-1.35,0,1.35): crt(b,x+dx,s*yc+f*1.2,2.5,90*f,True)
                    if i%2: crt(b,x-.7,s*yc+f*1.1,3.85,90*f,True); crt(b,x+.7,s*yc+f*1.1,3.85,90*f,True)
                    ochair(b,*q,0,-90*f+RU.uniform(-20,20),"PianoBlack")
for k,(nm,x) in enumerate((("LONDON",-50),("NEW YORK",-25),("TOKYO",19))):
    b.box(x-3.4,42.4,5.2,x+3.4,42.7,8.2,"PianoBlack"); sign(b,nm,x,42.75,5.5,.62,"SignWhite",90); h_=[16,11,1][k]
    b.lathe([(0,0),(.95,0)],24,"SignWhite") if False else None
    for i in range(24): a0,a1=2*math.pi*i/24,2*math.pi*(i+1)/24; b.poly([(x,42.72,7.2),(x-.85*math.cos(a0) if False else x+.85*math.cos(a1),42.72,7.2+.85*math.sin(a1)),(x+.85*math.cos(a0),42.72,7.2+.85*math.sin(a0))][::-1],"SignWhite")
    for ang,ln in ((90-30*(h_%12),.45),(90,.7)): a_=math.radians(ang); bar3(b,(x,42.75,7.2),(x-ln*math.cos(a_),42.75,7.2+ln*math.sin(a_)),.07,"PianoBlack")
b.box(28,42.3,5.6,62,42.7,7.6,"PianoBlack"); b.col=(.3,.6,.2); b.box(28.4,42.7,5.9,61.6,42.74,7.3,"TickerBoard","TBSEW")
for y in (-28,0,28): meeting(b,92,y,90,3); meeting(b,-91,y,90,3)
for x,y in ((80,-42),(80,42),(-78,42)): plant(b,x,y)
pict(b,-20,-42.8,5,-90,5,5,"G_OwnMap"); pict(b,14,-42.8,5,-90,7,4.2,"G_OwnWhiteboard","BrushedSteel")
for x,y in ((-34,-45),(34,-45),(-4,46),(4,-46)): hp("bin",x,y,0,0)
hp("copier",26,-45.2,0,-90); sign(b,"97",C153(690,858)[0],C153(690,858)[1]+.1,5.4,1.2,"DarkMetal",90); b.out("SM_Up_Fit97"); hqout("SM_Up_Fit97")
PL_OFF=PLANTS; PLANTS=[]
# ---------- core of floor 107, sheet A-A-166
def C166(px,py): return ((px-854.5)/9.3,(738-py)/9.38)
S166=[(615,338,835,600),(885,338,1200,603),(615,680,835,805),(885,672,1060,970),(885,970,1090,1140),(1155,680,1228,975),(1232,820,1290,990),(505,935,620,1130),(620,960,830,1095),(430,1095,640,1130),(1330,340,1482,380),(1270,1030,1292,1140),(1465,1040,1482,1130),(1330,1125,1482,1140)]
def core166(b,zc,mt,z0=0,skip=()):
    for i,(a_,c_,d_,e_) in enumerate(S166):
        if i in skip: continue
        x0,y1=C166(a_,c_); x1,y0=C166(d_,e_); lf={3:"E",5:"W"}.get(i,""); b.box(x0,y0,z0,x1,y1,zc,mt,"TB"+lf)
        if lf: cabwall(b,"y",x1 if lf=="E" else x0,y0,y1,z0,zc,mt,1 if lf=="E" else -1,[C166(0,py)[1] for py in (728,824,918)])    # express lifts 43 to 48
    b.box(C166(1060,0)[0],C166(0,975)[1]-.5,z0,C166(1155,0)[0],C166(0,975)[1],zc,mt,"TB")
    for px,py,ax in ((740,600,0),(1110,603,0),(700,680,0),(885,880,1),(835,740,1)): x,y=C166(px,py); door_(b,*((x-1.5,y-.02,x+1.5,y+.02) if not ax else (x-.02,y-1.5,x+.02,y+1.5)),z0,7,"HotelDoor",False)
def chair2(b,x,y,z,yaw,mt="Mauve"):                          # upholstered chair: domed seat, back in an arc with a round top, slim splayed legs
    if mt in ("Mauve","FabricRose","FabricBlue") and hq({"Mauve":"dining_armchair_mauve","FabricBlue":"banquet_chair_blue"}.get(mt,"banquet_chair_wine"),x,y,z,yaw): return
    c,s_=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); T=lambda u,v,w:(x+u*c-v*s_,y+u*s_+v*c,z+w)
    r0=[(.78,-.62),(.86,0),(.78,.62),(.3,.78),(-.62,.68),(-.72,0),(-.62,-.68),(.3,-.78)]; f=lambda k,w:[T(u*k,v*k,w) for u,v in r0]
    A,B_,C=f(1,1.3),f(1.03,1.48),f(.8,1.62)
    for i in range(8): j=(i+1)%8; b.poly([A[i],A[j],B_[j],B_[i]],mt); b.poly([B_[i],B_[j],C[j],C[i]],mt)
    b.poly(C,mt); b.poly(A[::-1],mt)
    n=5; pr=lambda i,o,w:(-.12-(.62+o)*math.cos(math.radians(-58+116*i/n)),(.80+o)*math.sin(math.radians(-58+116*i/n)),w); top=lambda i:2.45+.55*math.sin(math.pi*(i+.35)/(n+.7))
    for i in range(n):
        for o,q in ((0,1),(.13,-1)): P=[T(*pr(i,o,1.45)),T(*pr(i+1,o,1.45)),T(*pr(i+1,o+.03,top(i+1))),T(*pr(i,o+.03,top(i)))]; b.poly(P if q<0 else P[::-1],mt)
        b.poly([T(*pr(i,.03,top(i))),T(*pr(i+1,.03,top(i+1))),T(*pr(i+1,.16,top(i+1))),T(*pr(i,.16,top(i)))][::-1],mt)
    for i,q in ((0,1),(n,-1)): P=[T(*pr(i,0,1.45)),T(*pr(i,.13,1.45)),T(*pr(i,.16,top(i))),T(*pr(i,.03,top(i)))]; b.poly(P if q>0 else P[::-1],mt)
    for u,v,du,dv in ((.6,-.5,.1,-.06),(.6,.5,.1,.06),(-.5,-.5,-.14,-.06),(-.5,.5,-.14,.06)): bar3(b,T(u+du,v+dv,0),T(u,v,1.32),.09,"HotelDoor")
def table2(b,x,y,z,r,n,mt="Mauve",f0=45,seat=None,tw=1,fl=106):         # white cloth to near the floor, plates, glasses
    if hq("dining_table6" if r>2 else "dining_table4",x,y,z,f0):
        n=min(n,6) if r>2 else n
        for k in range(n):
            a=f0+360*k/n; c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); R_=(2.5 if r>2 else 1.84)+1.05
            if not(n==3 and k==2): chair2(b,x+c*R_,y+s*R_,z,a+180+RH.uniform(-9,9),mt)
            if seat and k in seat: SIT.append((tw,fl,x+c*R_,y+s*R_,z,a+180))
        return
    b.lathe([(r+.05,z+.75),(r+.02,z+2.4),(r,z+2.45),(0,z+2.45)],20,"Linen",x,y); b.lathe([(.5,z),(.5,z+.8)],8,"DarkMetal",x,y); b.lathe([(.13,z+2.45),(.17,z+2.72),(.13,z+2.75),(0,z+2.72)],8,"BrushedSteel",x,y)
    for q in range(3): a_=q*2.1+x; d=(math.cos(a_)*.16,math.sin(a_)*.16); bar3(b,(x,y,z+2.7),(x+d[0],y+d[1],z+3.25+.12*q),.025,"PlantLeaf" if False else "ParkGreen"); b.lathe([(0,z+3.18+.12*q),(.1,z+3.26+.12*q),(.05,z+3.33+.12*q),(0,z+3.3+.12*q)],6,"FlowerYellow",x+d[0],y+d[1])
    for k in range(n):
        a=f0+360*k/n; c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); px_,py_=x+c*(r-.5),y+s*(r-.5); b.lathe([(.38,z+2.47),(.42,z+2.5),(0,z+2.48)],10,"FrameWhite",px_,py_); b.lathe([(.1,z+2.45),(.03,z+2.6),(.1,z+2.85)],6,"ShopGlass",px_-s*.55,py_+c*.55)
        chair2(b,x+c*(r+.95),y+s*(r+.95),z,a+180,mt)
        if seat and k in seat: SIT.append((tw,fl,x+c*(r+.95),y+s*(r+.95),z,a+180))
def pipe(b,P,z,h=3.,mt="WhiteMetal",post=4.,w=.13,mids=(1.5,)):          # pipe rail through points on the floor
    for p,q in zip(P,P[1:]):
        n=max(1,round(math.dist(p,q)/post))
        for k in (h,)+tuple(mids): bar3(b,(*p,z+k),(*q,z+k),w if k==h else w*.7,mt)
        for i in range(n+1): x,y=p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n; bar3(b,(x,y,z),(x,y,z+h),w,mt)
def steps(b,x0,x1,y0,sg,z1,z0,mt,ax="x",tr=.95):              # treads from height z1 at y0 down to z0, going in direction sg
    n=max(1,round((z1-z0)/.5))-1; dz=(z1-z0)/(n+1)
    for i in range(n):
        a_,c_=y0+sg*tr*i,y0+sg*tr*(i+1); z=z1-dz*(i+1); lo,hi=min(a_,c_),max(a_,c_)
        b.box(*((x0,lo,z0,x1,hi,z) if ax=="x" else (lo,x0,z0,hi,x1,z)),mt,"B")
        e=(c_-sg*.12,c_); b.box(*((x0,min(e),z,x1,max(e),z+.015) if ax=="x" else (min(e),x0,z,max(e),x1,z+.015)),"Brass","B")
# ---------- floor 107 of 1 WTC: Windows on the World
ZC=17.3; b=B(); b.cap(octo(W-.36,7),.02,"DiningCarpet"); windows(b,ZC,True); core166(b,ZC,"HotelWood",2.0); G=lambda x0,y0,x1,y1,z,mt="DiningCarpet",sd="HotelWood",zb=0,sk="B":b.prism(clipc([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]),zb,z,sd,mt) if max(abs(x0),abs(x1))>99 and max(abs(y0),abs(y1))>99 else (b.box(x0,y0,zb,x1,y1,z-.02,sd,"TB"),b.box(x0,y0,z-.02,x1,y1,z,mt,sk))
G(-77,-46,88,46,2); G(-102.2,-46,-77,84,2); G(-77,66,88,84,2); G(-77,46,77,66,3.9); G(77,46,88,66,2); G(-24,-102.2,102.2,-46,2,"BarTerrazzo"); G(-102.2,-102.2,-24,-46,2,"HotelWood")
for x in (-46,2,50): steps(b,x-4,x+4,66,1,3.9,2,"DiningCarpet"); steps(b,x-4,x+4,84,1,2,0,"DiningCarpet")
steps(b,-6,6,46,-1,3.9,2,"DiningCarpet")
for y in (-24,36): steps(b,y-4,y+4,88,1,2,0,"DiningCarpet","y")
def glowrail(x0,x1,y,z,ax=0):                                # rail with a lit back panel, as between the tiers in the 1996 photo
    P=((x0,y),(x1,y)) if not ax else ((y,x0),(y,x1)); pipe(b,P,z,2.9,"BrushedSteel",5.); (b.box(x0,y-.06,z+.25,x1,y+.06,z+1.9,"HotelWood") if not ax else b.box(y-.06,x0,z+.25,y+.06,x1,z+1.9,"HotelWood"))
for a_,c_ in ((-77,-50.5),(-41.5,-2.5),(6.5,45.5),(54.5,77)): glowrail(a_,c_,65.8,3.9)
for a_,c_ in ((-77,-50.5),(-41.5,-2.5),(6.5,45.5),(54.5,87.8)): glowrail(a_,c_,83.8,2)
for a_,c_ in ((-46,-28.5),(-19.5,31.5),(40.5,83.8)): glowrail(a_,c_,87.8,2,1)
for x in (-77,77): pipe(b,((x,46.2),(x,65.8)),3.9,2.9,"BrushedSteel",5.)
for a_,c_ in ((-77,-6.3),(6.3,77)): pipe(b,((a_,46.2),(c_,46.2)),3.9,2.9,"BrushedSteel",5.)
# tables: window level, middle level, upper level with curved banquettes
k=0
for x in [-70+11*i for i in range(15)]:
    if min(abs(x-v) for v in (-46,2,50))<5: continue
    table2(b,x,94.5,0,1.75,4,seat=((0,2),(1,3),(),(2,),(0,1))[k%5],fl=107); k+=1
for y in [-40+10.5*i for i in range(11)]:
    if min(abs(y-v) for v in (-24,36))<4.5: continue
    table2(b,96,y,0,1.75,4,seat=((1,),(0,2),(),(1,2,3))[k%4],fl=107); k+=1
for x in (-68,-57,-34,-22,-11,14,60,71,82): table2(b,x,75,2,1.75,4,seat=((),(0,1),(3,),())[k%4],fl=107); k+=1
def banquette(x,y,z,r,a0,a1,mt="CreamLeather"):                   # curved seat with glowing back
    n=10
    for i in range(n):
        A0,A1=math.radians(a0+(a1-a0)*i/n),math.radians(a0+(a1-a0)*(i+1)/n); P=lambda q,a:(x+q*math.cos(a),y+q*math.sin(a))
        for r0,r1,h0,h1,m_ in ((r,r+1.6,0,1.45,mt),(r+1.6,r+2.05,0,3.1,mt)): Q=[P(r0,A0),P(r1,A0),P(r1,A1),P(r0,A1)]; b.wall(Q,z+h0,z+h1,m_); b.cap(Q,z+h1,m_)
        Q=[P(r+2.05,A0),P(r+2.2,A0),P(r+2.2,A1),P(r+2.05,A1)]; b.wall(Q,z+.4,z+2.4,"AmberGlow"); b.cap(Q,z+2.4,"BrushedSteel"); bar3(b,(*P(r+2.1,A0),z+3.4),(*P(r+2.1,A1),z+3.4),.14,"BrushedSteel")
for i,x in enumerate((-66,-52,-38,-24,24,38,52,66)):
    table2(b,x,56,3.9,2.4,3,f0=30,seat=((0,),(1,2),(),(0,1,2))[i%4],fl=107); banquette(x,56,3.9,2.9,200,340)
# buffet island, middle level
ob=[(26+10*math.cos(math.radians(22.5+45*i)),75+5.6*math.sin(math.radians(22.5+45*i))) for i in range(8)]; b.prism(ob,2,4.9,"HotelWood","DarkGranite"); ib=[(26+(x-26)*.6,75+(y-75)*.55) for x,y in ob]; b.prism(ib,4.9,5.7,"HotelWood","DarkGranite")
for x,y in ob: b.lathe([(.95,4.92),(1,5),(.85,5.55),(.45,5.95),(0,6.05)],14,"Brass",26+(x-26)*.8,75+(y-75)*.78)
# folded white ceiling over the dining room, flat elsewhere
RF=random.Random(96); gx=[-102+12.75*i for i in range(17)]; gy=[46,57,68,79,90,101.5]; H_={}
for i,x in enumerate(gx):
    for j,y in enumerate(gy): e=i in(0,16) or j in(0,5); H_[i,j]=(x+(0 if e else RF.uniform(-1.6,1.6)),y+(0 if e else RF.uniform(-1.4,1.4)),14.2 if e else (11.4 if (i+j)%2 else 14.9))
for i in (0,16): H_[i,5]=(math.copysign(97.6,gx[i]),97.4,14.2)        # the corners of the tower are cut
for i in range(16):
    for j in range(5):
        a_,c_,d_,e_=H_[i,j],H_[i+1,j],H_[i+1,j+1],H_[i,j+1]
        for t in (((a_,c_,d_),(a_,d_,e_)) if (i+j)%2 else ((a_,c_,e_),(c_,d_,e_))): b.poly(t[::-1],"FacetWhite")
        if (i+j)%3==0: m_=[(a_[q]+c_[q]+d_[q])/3 for q in range(3)]; b.lathe([(.3,m_[2]-.12 if False else min(a_[2],c_[2],d_[2])*.35+m_[2]*.65-.05),(0,min(a_[2],c_[2],d_[2])*.35+m_[2]*.65-.05)],8,"HotelDownlight",m_[0],m_[1])
for R4 in ((-102.6,-46,102.6,46,12.2,"HotelCeiling"),(-102.6,-102.6,-24,-46,11.6,"DeepBlue"),(-24,-102.6,102.6,-46,14.2,"DuskBrown")): x0,y0,x1,y1,z,mt=R4; b.poly([(*p,z) for p in clipc([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])][::-1],mt)
b.poly([(-102.6,46,11.4),(102.6,46,11.4),(102.6,46,ZC),(-102.6,46,ZC)][::-1],"FacetWhite"); b.poly([(-102.6,-46,11.6),(102.6,-46,11.6),(102.6,-46,14.3),(-102.6,-46,14.3)],"DuskBrown"); b.box(-102.6,-46.2,11.55,102.6,-45.8,12.25,"HotelWood","")
for x in range(-96,100,8):
    for y in (-42,-30,-18,-6,10,22,34):
        if (abs(x)>74 or y==10) : b.lathe([(0,12.18),(.35,12.18)],8,"HotelDownlight",x,y)
# reception with the screen behind the desk, lounge on the west side
b.box(-60,-18,2,-57,-6,5.4,"HotelWood"); b.box(-60.4,-18.4,5.4,-56.6,-5.6,5.6,"DarkGranite"); b.box(-66.2,-21,2,-65.72,-3,10.5,"HotelWood"); b.box(-65.72,-21,2,-65.69,-3,10.5,"Brass")
for i in range(9):
    for j in range(4): cx,cy=-19.6+i*1.95,3.1+j*1.9; r=.75; q=[(-65.66,cy_ if False else cx+r*math.cos(math.radians(45*k_)),cy+r*math.sin(math.radians(45*k_))) for k_ in range(8)]; b.poly(q,["DeepBlue","FlowerYellow","Linen","Leather"][(i*3+j)%4])
sign(b,"WINDOWS ON THE WORLD",-65.6,-12,9.3 if False else 10.75,.95,"Brass",0)
for y in (-36,-20,20,36,58,76):
    for x in (-97,-87):
        if y in (-20,36,58): SIT.append((1,107,x+.1,y,2,0 if x<-90 else 180))
# The Greatest Bar on Earth: polygonal wood bar under rings of light, patterned terrazzo, tall tables, steel stools
BX,BY=44,-74; ang=lambda r,a:(BX+r*math.cos(math.radians(a)),BY+r*math.sin(math.radians(a))); o_=lambda r:[ang(r,22.5+45*i) for i in range(8)]
def ringband(r0,r1,z0,z1,mt,top=None,n=8,a0=0,a1=360,rot=22.5,out=True):
    for i in range(n):
        A0,A1=rot+a0+(a1-a0)*i/n,rot+a0+(a1-a0)*(i+1)/n; p,q,s,t=ang(r0,A0),ang(r1,A0),ang(r1,A1),ang(r0,A1)
        b.poly([(*q,z0),(*s,z0),(*s,z1),(*q,z1)],mt); b.poly([(*t,z0),(*p,z0),(*p,z1),(*t,z1)],mt); b.poly([(*p,z1),(*q,z1),(*s,z1),(*t,z1)],top or mt); b.poly([(*t,z0),(*s,z0),(*q,z0),(*p,z0)],mt)
ringband(9.6,11,2,5.3,"HotelWood","DarkGranite"); ringband(9.2,12,5.3,5.55,"HotelWood","DarkGranite"); b.prism(o_(3.2),2,5.2,"HotelWood","DarkGranite")
for i in range(26): a=i*360/26; x,y=ang(2.6,a); b.lathe([(.13,5.2),(.13,5.9),(.05,6.15),(.05,6.4)],6,["ChairGreen","Brass","FabricRed","FrameWhite"][i%4],x,y)
b.lathe([(.35,5.2),(.35,14.2)],12,"BrushedSteel",BX,BY)
for i in range(24):
    a=i*15+4; x,y=ang(14,a)
    if i%5==1: SIT.append((1,-107,x,y,2.95,a+180))          # negative floor: a bar stool
    if hq("bar_stool",x,y,2,a+180): continue
    b.lathe([(.62,4.45),(.66,4.55),(.6,4.65),(0,4.66)],14,"BrushedSteel",x,y)
    for q in range(4): c_=math.radians(45+90*q); bar3(b,(x+.35*math.cos(c_),y+.35*math.sin(c_),4.5),(x+.62*math.cos(c_),y+.62*math.sin(c_),2),.09,"BrushedSteel")
for r0,r1,z,a0,a1 in ((20,22.6,12.4,-40,250),(14.5,16.6,11.9,20,330),(9.5,11.2,11.4,80,410),(4.5,6.2,10.9,140,470)):
    ringband(r0,r1,z,z+1.1,"CopperRing",None,40,a0,a1)
    for i in range(int((r0+r1)/3.4)): a=a0+(a1-a0)*(i+.5)/int((r0+r1)/3.4); x,y=ang((r0+r1)/2,a+22.5); b.lathe([(.05,z),(.22,z-.05),(.3,z-.55),(0,z-.6)],10,"SconceGlow",x,y)
for x,y,a in ((14,-60,20),(10,-84,80),(24,-96,10),(70,-94,-30),(82,-74,60),(76,-56,10),(92,-60,40),(92,-90,-20)):
    P=[(2.6,-.9),(2.9,0),(2.4,1),(.8,.75),(-.8,.75),(-2.4,1),(-2.9,0),(-2.6,-.9),(-.9,-1.1),(.9,-1.1)]; c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); Q=[(x+u*c_-v*s_,y+u*s_+v*c_) for u,v in P]; b.prism(Q,5.3,5.5,"HotelWood"); b.cap(Q,5.3,"HotelWood",False)
    for u in (-1.5,1.5): b.lathe([(.9,2),(.9,2.1),(.14,2.15),(.14,5.3)],10,"DarkMetal",x+u*c_,y+u*s_)
pipe(b,((-20,-46.3),(-6,-46.3)),2,3.2,"BrushedSteel",4.); pipe(b,((30,-46.3),(70,-46.3)),2,3.2,"BrushedSteel",4.)
for x in range(-18,102,10):                                  # small lamps in the dark ceiling
    for y in range(-98,-46,9): b.lathe([(.42,14.17),(.3,14.12),(0,14.12)],10,"HotelDownlight",x,y)
dr_=[C166(*q) for q in ((740,600),(1110,603),(700,680))]; ym,yn=max(C166(r_[0],r_[1])[1] for r_ in S166),min(C166(r_[2],r_[3])[1] for r_ in S166)
for r_ in S166:                                              # framed pictures with small lamps on the outer walls of the core; own pictures, places ESTIMATED
    x0,y1=C166(r_[0],r_[1]); x1,y0=C166(r_[2],r_[3]); n_=int((x1-x0)//13)
    for i in range(n_):
        x=x0+(x1-x0)*(i+.5)/n_
        for y,s_,on in ((y1,1,y1>ym-14),(y0,-1,y0<yn+14)):
            if not on or any(abs(x-q[0])<4.5 and abs(y-q[1])<4 for q in dr_): continue
            b.box(x-2.6,min(y,y+s_*.12),5.3,x+2.6,max(y,y+s_*.12),9.1,"Brass"); q=[(x+s_*2.4,5.5),(x-s_*2.4,5.5),(x-s_*2.4,8.9),(x+s_*2.4,8.9)]; b.poly([(u,y+s_*.14,v) for u,v in q],f"G_Art{(i*3+int(abs(x)))%4+1}",None,((0,0),(1,0),(1,1),(0,1)))
            b.box(x-1.2,min(y,y+s_*.7),9.55,x+1.2,max(y,y+s_*.7),9.7,"Brass"); b.box(x-1.1,min(y+s_*.45,y+s_*.65),9.5,x+1.1,max(y+s_*.45,y+s_*.65),9.55,"SconceGlow")
LOUNGE=[(-12,-58),(-12,-76),(-9,-94),(60,-54.5),(62,-97),(38,-54.5),(38,-98),(95,-75)]     # armchairs round low tables, places ESTIMATED; the furniture itself comes in rooms.py
for i,(x,y) in enumerate(LOUNGE):
    for k in range(4 if i%2 else 3):
        a=(90 if i%2 else 120)*k+25*i; 
        if (i+k)%3!=1: SIT.append((1,107,x+3.9*math.cos(math.radians(a)),y+3.9*math.sin(math.radians(a)),2,a+180))
# Wild Blue: steakhouse in the south-west corner
b.box(-24.2,-101.8,2,-23.8,-68,14.2,"HotelWood","TB"); b.box(-24.2,-58,2,-23.8,-46,14.2,"HotelWood","TB"); b.box(-24.2,-68,10,-23.8,-58,14.2,"HotelWood","T"); b.box(-77,-46.2,2,-24.2,-45.8,11.6,"HotelWood","TB"); sign(b,"WILD BLUE",-23.7,-63,10.6,1.5,"SignWhite",0)
k=0
for x in (-94,-82,-70,-58,-46,-34):
    for y in (-94,-81,-60):
        if x>-40 and y==-60: continue
        table2(b,x,y,2,1.75,4,"FabricBlue",seat=((0,),(),(1,3),(2,))[k%4],fl=107); k+=1; b.lathe([(.05,11.6),(.05,9.2),(.7,8.6),(.62,8.6),(0,9)],12,"SconceGlow",x,y)
b.out("SM_Up_Windows"); hqout("SM_Up_Windows")
# ---------- floor 106 of 1 WTC: banquet rooms
b=B(); b.cap(octo(W-.36,7),.02,"DiningCarpet"); b.cap(octo(W-.36,7),9.6,"HotelCeiling",False); windows(b,9.6,False); core166(b,9.6,"HotelWall")
for s in (1,-1):
    for i,x in enumerate((-84,-63,-42,-21,0,21,42,63,84)):
        for y in (58,74,90): table2(b,x,s*y,0,2.6,8,"FabricBlue" if s>0 else "FabricRose",22.5); [b.lathe([(0,9.58),(.35,9.58)],8,"HotelDownlight",x+dx,s*y+7) for dx in (-5,5)]
for s in (1,-1): b.box(s*88-2,-24,0,s*88+2,24,3.6,"HotelWood","B"); b.box(s*88-2.3,-24.3,3.6,s*88+2.3,24.3,3.75,"DarkGranite")
b.out("SM_Up_Banquet"); hqout("SM_Up_Banquet")
# Look of the visitor floor after dated photos (S42): white round tube loops and hoops, tilted white monitors, pale shiny floor, orange-red panels with quarter names, tiled food court under neon. Their exact places on the floor are ESTIMATES.
def tube_(b,P,r_,mt,n=10,close=False):                       # round tube along a line of points
    P=[Vector(q) for q in P]; R0=[]; up=None
    for i,q in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if up is None: up=Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))
        s_=d.cross(up).normalized(); up=s_.cross(d).normalized(); R0.append([q+s_*(r_*math.cos(2*math.pi*k/n))+up*(r_*math.sin(2*math.pi*k/n)) for k in range(n)])
    N0=[[(v-P[i]).normalized() for v in g] for i,g in enumerate(R0)]
    for i in range(len(P)-1):
        for k in range(n): k1=(k+1)%n; b.poly([tuple(R0[i][k]),tuple(R0[i+1][k]),tuple(R0[i+1][k1]),tuple(R0[i][k1])][::-1],mt,[tuple(N0[i][k]),tuple(N0[i+1][k]),tuple(N0[i+1][k1]),tuple(N0[i][k1])][::-1])
def arc_(cx,cz,r_,a0,a1,n): return [(cx+r_*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r_*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def hoop(b,f,x0,x1,h_=3.25,r_=.55):                          # rail with round corners and one bar at half height
    L_=[(x0,0)]+arc_(x0+r_,h_-r_,r_,180,90,4)+arc_(x1-r_,h_-r_,r_,90,0,4)+[(x1,0)]; tube_(b,[f(*q) for q in L_],.085,"FrameWhite",8); tube_(b,[f(x0,1.7),f(x1,1.7)],.06,"FrameWhite",6)
def monitor(b,x,y,z,yaw):                                    # white box on a dark foot, screen tilted towards the visitor
    put(b,x,y,z,yaw,[(-.75,-.75,0,.75,.75,.35,"DarkMetal"),(-.22,-.22,.35,.22,.22,2.0,"DarkMetal")]); c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); T_=math.radians(38)
    def g(u,v,w): u2,w2=u*math.cos(T_)-w*math.sin(T_),u*math.sin(T_)+w*math.cos(T_); return (x+u2*c-v*s,y+u2*s+v*c,z+3.0+w2)
    q=[(-1.15,-1.05),(1.15,-1.05),(1.15,1.05),(-1.15,1.05)]
    for k in range(4): u,v=q[k],q[(k+1)%4]; b.poly([g(*u,-1.),g(*v,-1.),g(*v,.75),g(*u,.75)],"FrameWhite")
    b.poly([g(*u,.75) for u in q],"FrameWhite"); b.poly([g(*u,-1.) for u in q[::-1]],"FrameWhite"); b.col=ru(); b.poly([g(u*.8,v*.82,.77) for u,v in q],"ScreenGlow")
def loops(b,f,x0,sg):                                        # a pair of thick white tubes: along the ceiling, round in a loop, back at knee height and into the floor
    for o in (0,1.05):
        L_=[(x0+sg*18,10.5)]+[(x0+sg*q[0],q[1]) for q in arc_(4.4,6.3,4.2,90,270,18)]+[(x0+sg*10.5,2.1)]+[(x0+sg*q[0],q[1]) for q in arc_(10.5,1.1,1.0,90,0,5)]+[(x0+sg*11.5,0)]; tube_(b,[f(u+sg*o*.35,o,v) for u,v in L_],.27,"FrameWhite",12)
def slant(b,f,s_,x,size,mt):                                 # lettering on a leaning panel
    t=B(); text(t,s_,0,0,0,size,mt)
    for i in range(0,len(t.f),2): b.poly([f(x+t.v[k][0],t.v[k][2]) for k in t.f[i]],mt)
def names(b,r,x0,x1,yi,words):                               # orange-red panel that leans out over the visitors
    t,bx=side(r); f=lambda u,v:(*t(-u,yi-.02-.55*(v/3.4)),DK+7.7+v); g=lambda u,v,d:(*t(u,yi+d-.55*(v/3.4)),DK+7.7+v)
    b.poly([g(x1,0,0),g(x0,0,0),g(x0,3.4,0),g(x1,3.4,0)],"NeighborRed"); b.poly([g(x0,0,0),g(x1,0,0),(*t(x1,yi+2.5),DK+7.7),(*t(x0,yi+2.5),DK+7.7)],"DarkMetal")
    for u,sg in ((x0,-1),(x1,1)):
        for d_ in (0,.05*sg): q=[g(u-d_,0,0),g(u-d_,3.4,0),(*t(u-d_,yi+2.5),DK+11.1),(*t(u-d_,yi+2.5),DK+7.7)]; b.poly(q if d_ else q[::-1],"NeighborRed") if sg>0 else b.poly(q[::-1] if d_ else q,"NeighborRed")
    n=len(words)
    for i,w_ in enumerate(words): slant(b,f,w_,-(x0+(x1-x0)*(i+.5)/n),(1.35 if i%2 else 1.05),"SignWhite") if False else slant(b,f,w_,-(x0+(x1-x0)*(i+.5)/n),1.2,"SignWhite")
# ---------- floor 107 of 2 WTC: Top of the World
DK=2.0; b=B(); b.cap(octo(W-.36,7),.02,"DeckPale"); windows(b,ZC,True); RIM=96.5; b.prism(octo(RIM,9),0,DK,"WhiteMetal","DeckPale"); core166(b,ZC,"DeckTeal",DK)
HO=(-10.,72.,47.,63.); holed(octo(W-1.2,7),[[(HO[0],HO[2]),(HO[1],HO[2]),(HO[1],HO[3]),(HO[0],HO[3])]],13.2,"DeckCeiling",False)
b.box(-W+1.2,-W+1.2,13.2,W-1.2,W-1.2,13.25,"DarkMetal","TBNSEW") if False else None
for r in range(4):                                           # sunken row at the glass: bench along the rim, white rails, steps every 33 ft
    t,bx=side(r); yr=W-RIM; gaps=[-66.7,-33.3,0,33.3,66.7]; ed=[-88]+[v for g_ in gaps for v in (g_-2.6,g_+2.6)]+[88]
    for a_,c_ in zip(ed[::2],ed[1::2]):
        bx(b,a_+.3,yr-1.7,0,c_-.3,yr,1.5,"WhiteMetal"); nh=max(1,round((c_-a_-.6)/5.2)); wh=(c_-a_-.6)/nh
        for k_ in range(nh): hoop(b,lambda u,v:(*t(u,yr+.15),DK+v),a_+.3+k_*wh+.18,a_+.3+(k_+1)*wh-.18)
    for g_ in gaps:
        for i in range(3): bx(b,g_-2.5,yr-.95*(i+1),0,g_+2.5,yr-.95*i,1.5-.5*i,"DeckPale"); 
        for s in (-2.5,2.5): p,q,u=t(g_+s,yr+.15),t(g_+s,yr-3.0),t(g_+s,yr-3.0); bar3(b,(*p,DK+3.1),(*q,3.0),.16,"WhiteMetal"); bar3(b,(*q,0),(*q,3.0),.16,"WhiteMetal"); bar3(b,(*t(g_+s,yr+.15),DK),(*p,DK+3.1),.16,"WhiteMetal")
    bx(b,-88,4.0,12.0,88,7.2,13.2,"DarkMetal","")            # dark band above the windows
    for i in range(6): monitor(b,*t(-77+i*31,yr+1.7),DK,90*r-90)      # 24 monitors that name the sights (published number)
def globe(x,y,z=DK,h=8.): b.lathe([(.55,z),(.6,z+.4),(.2,z+.6),(.16,z+h-1.4),(.3,z+h-1.25),(.3,z+h-1.1)],14,"ChairGreen",x,y); b.lathe([(.85*math.sin(math.pi*i/10),z+h-.35-.85*math.cos(math.pi*i/10)) for i in range(11)],18,"GreenGlobe",x,y)
# east side (tower frame south): food court with a subway look, tables among trees as in a park
YF=-49.
b.box(-60,YF-.6,DK,60,-42.6,DK+10.2,"SubwaySteel","B"); b.box(-60.3,YF-1.0,DK+7.9,60.3,YF-.5,DK+11.1,"TileWhite"); b.box(-60.3,YF-1.03,DK+8.0,60.3,YF-.97,DK+8.35,"PianoBlack"); b.box(-60.3,YF-1.05,DK+3.4,60.3,YF-.55,DK+3.65,"DarkGranite")
for x in range(-59,61,2): b.box(x-.17,YF-1.05,DK+8.02,x+.17,YF-1.0,DK+8.33,"FabricRed","N")
for x in (-60,-30,0,24,60): b.box(x-.6,YF-1.6,DK,x+.6,YF-.6,DK+11.1,"DeckTeal","B")
for y in (-52.5,-58,-84.5): b.box(-62,y-.35,DK+10.2,62,y+.35,DK+11.0,"DeckTeal")
for i in range(14):                                          # dish lamps on rods
    x=-58.5+9*i; b.lathe([(.05,DK+11.),(.05,DK+9.7),(.22,DK+9.55),(.3,DK+9.25),(1.0,DK+8.95),(1.0,DK+8.9),(.28,DK+9.15),(0,DK+9.2)],14,"BrushedSteel",x,-56.2); b.lathe([(.2,DK+9.1),(.24,DK+8.9),(0,DK+8.7)],10,"SconceGlow",x,-56.2)
b.box(-62,-60.5,DK,62,YF-1.0,DK+.025,"TileCream","B"); b.box(-62,-60.9,DK,62,-60.2,DK+.03,"DarkGranite","B")
# neon over the end of the food court: red and green tubes under a mirror
b.box(62.5,-84,DK+10.95,77,-46,DK+11.1,"Chrome")
for k in range(9):
    o=.55*k; mt_n="NeonGreen" if k in (3,4) else "NeonRed"; tube_(b,[(63.2+o,-83,DK+10.75),(63.2+o,-53+o*.2,DK+10.75),(64.4+o,-51.5+o*.2,DK+10.75),(76.4,-51.5+o,DK+10.75)],.05,mt_n,6) 
MENU_=[("PIZZA",("Cheese slice","Pepperoni slice","Sausage roll","Garlic bread","Garden salad")),("HOT DOGS",("All beef frank","Chili dog","French fries","Onion rings","Lemonade")),("DELI",("Turkey hero","Tuna on rye","Bagel & butter","Soup of the day","Cole slaw")),("COFFEE",("Regular coffee","Cappuccino","Hot chocolate","Muffins","Pretzels")),("DRINKS",("Cola","Iced tea","Orange juice","Spring water","Milk"))]   # what stood on the boards is not known: ESTIMATE
for i in range(10):
    x=-54+12*i
    if i%2==0:                                               # tiled wall with steel shelves: cups, jars, boxes
        b.box(x-4.2,YF-.72,DK+3.7,x+4.2,YF-.6,DK+7.9,"SubwaySteel","B"); b.box(x-4,YF-.76,DK+3.85,x+4,YF-.72,DK+7.75,"TileWhite","B")
        for z in (DK+4.75,DK+6.2):
            put(b,x,YF-1.22,z,0,[(-3.9,-.45,0,3.9,.45,.07,"BrushedSteel")]); [put(b,x+u,YF-1.0,z-.42,0,[(-.05,-.05,0,.05,.22,.42,"BrushedSteel")]) for u in (-3.4,0,3.4)]; u=-3.6
            while u<3.5:
                k_=RH.randrange(5); y_=YF-1.22+RH.uniform(-.08,.08); z1=z+.07
                if k_==0: [b.lathe([(.15,z1+.0),(.11,z1+.55),(0,z1+.55)],12,"FrameWhite",x+u+.34*q,y_) for q in range(3)]; u+=1.05
                elif k_==1: w_=RH.uniform(.5,.9); put(b,x+u+w_/2,y_,z1,RH.uniform(-5,5),[(-w_/2,-.3,0,w_/2,.3,RH.uniform(.45,.85),["PutTan","NeighborRed","FabricBlue","Linen"][RH.randrange(4)])]); u+=w_+.12
                elif k_==2: [b.lathe([(.16,z1),(.17,z1+.05),(.17,z1+.5),(.12,z1+.58),(.12,z1+.66),(0,z1+.68)],14,["FlowerYellow","NeighborRed","Leather","ParkGreen"][RH.randrange(4)],x+u+.1+.38*q,y_) for q in range(2)]; u+=.85
                elif k_==3: b.lathe([(.36,z1),(.38,z1+.7),(.40,z1+.72),(.36,z1+.74),(.1,z1+.8),(.08,z1+.88),(0,z1+.88)],20,"BrushedSteel",x+u+.4,y_); u+=.95
                else: b.lathe([(.28,z1),(.36,z1+.06*6),(.33,z1+.36),(0,z1+.33)],18,"FrameWhite",x+u+.35,y_); u+=.85
        continue
    h_,l_=MENU_[i//2]; b.box(x-4.1,YF-.74,DK+3.7,x+4.1,YF-.6,DK+7.9,"DarkMetal","B"); b.box(x-3.95,YF-.78,DK+3.85,x+3.95,YF-.74,DK+7.75,"MenuGlow","TB"); b.box(x-3.95,YF-.80,DK+6.85,x+3.95,YF-.78,DK+7.75,"NeighborRed","B")
    sign(b,h_,x,YF-.83,DK+7.02,.62,"SignWhite",-90)
    for k,w_ in enumerate(l_): sign(b,w_,x,YF-.82,DK+6.32-.55*k,.36,"DuskBrown",-90)
for s_,x,w_ in (("Sbarro Street Station",-45,17),("Nathan's",15,9),("Coffee",46,8)):
    b.box(x-w_/2,YF-1.35,DK+8.75,x+w_/2,YF-1.0,DK+10.75,"PutTan","N"); b.box(x-w_/2-.8,YF-1.3,DK+9.25,x+w_/2+.8,YF-1.0,DK+10.25,"PutTan","N"); sign(b,s_,x,YF-1.4,DK+9.35,1.25,"DeckTeal",-90)
b.box(-62,-84,DK,62,-60.9,DK+.03,"ParkGreen","B")
for x0_,x1_ in ((-61.5,-33),(-27,-3),(3,27),(33,61.5)): pipe(b,((x0_,-61.2),(x1_,-61.2)),DK,3.2,"DeckTeal",.75,.09,(.4,))
CAFE=B(); CAFE.lathe([(.05,1.36),(.70,1.38),(.76,1.43),(.76,1.47),(.70,1.51),(.35,1.47),(0,1.46)],20,"ChairGreen")      # steel garden chair, front +x
for u,v in ((.5,-.46),(.5,.46),(-.5,-.46),(-.5,.46)): bar3(CAFE,(u,v,1.40),(u*1.32,v*1.28,.03),.085,"ChairGreen"); CAFE.lathe([(0,0),(.07,0),(.07,.06),(0,.07)],8,"PianoBlack",u*1.32,v*1.28)
_ar=[(-.74-.12*math.sin(math.pi*i/8),-.60+1.20*i/8,2.35+.40*math.sin(math.pi*i/8)) for i in range(9)]; [bar3(CAFE,p,q,.095,"ChairGreen") for p,q in zip(_ar,_ar[1:])]
for v in (-.6,.6): bar3(CAFE,(-.52,v*.8,1.42),(-.74,v,2.35),.095,"ChairGreen")
_lo=[(-.60-.05*math.sin(math.pi*i/8),-.53+1.06*i/8,1.80) for i in range(9)]; [bar3(CAFE,p,q,.06,"ChairGreen") for p,q in zip(_lo,_lo[1:])]; [bar3(CAFE,_lo[i],_ar[i],.055,"ChairGreen") for i in range(1,8)]; CAFE.out("SM_CafeChair",maxd=5500)
def tray(b,x,y,z,yaw):                                       # what is left of lunch: tray, cup with straw, plate, napkin
    put(b,x,y,z,yaw,[(-.62,-.46,0,.62,.46,.05,["DuskBrown","NeighborRed","MatGrey"][RH.randrange(3)])]); c=loc(x,y,yaw,.36,.24); b.lathe([(.105,z+.05),(.145,z+.42),(.15,z+.44),(0,z+.44)],14,"FrameWhite",*c); bar3(b,(*c,z+.42),(c[0]+.05,c[1]+.03,z+.68),.025,"FabricRed")
    c=loc(x,y,yaw,-.15,-.05); b.lathe([(.18,z+.05),(.32,z+.10),(.30,z+.11),(0,z+.07)],18,"FrameWhite",*c); b.lathe([(.2,z+.08),(.22,z+.15),(.12,z+.2),(0,z+.21)],10,["Leather","FlowerYellow","NeighborRed"][RH.randrange(3)],*c); put(b,*loc(x,y,yaw,.35,-.22),z+.05,yaw+RH.uniform(-30,30),[(-.14,-.14,0,.14,.14,.03,"Linen")])
for i,x in enumerate(range(-54,60,18)):
    for j,y in enumerate((-61,-70,-79)):
        b.lathe([(0,DK+2.38),(1.44,DK+2.38),(1.52,DK+2.41),(1.55,DK+2.45),(1.52,DK+2.50),(1.46,DK+2.51),(1.44,DK+2.50),(0,DK+2.50)],36,"ChairGreen",x+(j%2)*4,y); [tray(b,x+(j%2)*4+.85*math.cos(q_),y+.85*math.sin(q_),DK+2.5,math.degrees(q_)+90) for q_ in ([RH.uniform(0,6)] if RH.random()<.6 else [])]; b.lathe([(.8,DK),(.1,DK+.15),(.1,DK+2.4)],8,"ChairGreen",x+(j%2)*4,y)
        for q in range(3): a=120*q+17*i+40*j; c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); HQB.append(("SM_CafeChair",x+(j%2)*4+2.4*c_,y+2.4*s_,DK,(a+180+RH.uniform(-22,22))%360,False)); (i+j+q)%4==0 and SIT.append((2,107,x+(j%2)*4+2.4*c_,y+2.4*s_,DK,a+180))
for x in (-63,-42,-21,0,21,42,63): globe(x,-85.6)
for x,y in ((-60,-66),(-24,-65),(12,-74.5),(48,-65),(61,-76)): plant(b,x,y,DK)
# west side: gift shop, table model of Manhattan, escalators up
b.box(-74,43.5,DK,-71.4,66,DK+9,"DeckTeal"); b.box(-62,42.9,DK+7.8,-26,43.3,DK+10.6,"PutTan","S"); sign(b,"THE PROP SHOP",-44,43.35,DK+8.4,1.7,"DuskBrown",90)
b.box(-66,58,DK,-52,60.6,DK+3.4,"HotelWood","B")
M7=json.load(open(os.path.join(R,"export","city","model750.json"))); K7=1/1650.; mt_=lambda p:(-44+ (p[1]-30600)*K7,78-(p[0]+800)*K7)      # island lies along the room, north to the north
b.box(-68,70,DK,-20,86,DK+2.7,"DarkMetal","B"); b.box(-68.2,69.8,DK+2.7,-19.8,86.2,DK+2.78,"ModelWater"); lp=[mt_(p) for p in M7["land"]]; b.prism(lp,DK+2.78,DK+2.86,"Putty")
for cx_,cy_,w_,h_,a_,zz in M7["box"]:
    x,y=mt_((cx_,cy_)); put(b,x,y,DK+2.86,a_-90,[(-w_/2*K7,-h_/2*K7,0,w_/2*K7,h_/2*K7,zz*K7*1.35,"Linen")])
for T_ in (L.T1,L.T2): x,y=mt_(T_); put(b,x,y,DK+2.86,0,[(-104*K7,-104*K7,0,104*K7,104*K7,1365*K7*1.35,"BrushedSteel")])
pipe(b,((-69.5,68.5),(-18.5,68.5),(-18.5,87.5),(-69.5,87.5),(-69.5,68.5)),DK,3.,"BrushedSteel",6.,.13,())
# escalators: 107 to a landing at 37.2 ft, turn, up to the platform. Drawn as steps one can climb.
ZL,ZT=37.2,L.DECK_TOP-L.FL[107]; X0,X1=-1.,60.; wellw=lambda x0,y0,x1,y1,z0,z1,mt="DeckTeal":b.box(x0,y0,z0,x1,y1,z1,mt,"TB")
def flight(xa,xb,y0,y1,za,zb):
    n=round((zb-za)/.64)
    for k_ in range(n): u,v=xa+(xb-xa)*k_/n,xa+(xb-xa)*(k_+1)/n; z=za+(zb-za)*(k_+1)/n; b.box(u,y0+.7,z-(1.6 if k_ else z-za),v,y1-.7,z,"DarkMetal","")
    for y in (y0,y1-.7):
        for a_,c_,f_ in ((y,y+.7,0),): b.poly([(xa,a_,za-1.8),(xb,a_,zb-1.8),(xb,a_,zb+2.9),(xa,a_,za+2.9)],"BrushedSteel"); b.poly([(xa,c_,za+2.9),(xb,c_,zb+2.9),(xb,c_,zb-1.8),(xa,c_,za-1.8)],"BrushedSteel"); b.poly([(xa,a_,za+2.9),(xb,a_,zb+2.9),(xb,c_,zb+2.9),(xa,c_,za+2.9)],"DarkMetal"); b.poly([(xa,c_,za+2.9),(xb,c_,zb+2.9),(xb,a_,zb+2.9),(xa,a_,za+2.9)],"DarkMetal")
flight(X1,X1-61,47.6,54.4,DK,ZL); flight(X1-61,X1,55.6,62.4,ZL,ZT)
b.box(-10,47,ZL-.6,X0,63,ZL,"DeckGrey",""); b.box(X1,55.6,ZT-.6,72,63,ZT,"DeckBlue",""); b.box(X1-.2,55.05,ZT-.6,72,55.6,ZT+3.6,"DeckTeal",""); bar3(b,(X1-.2,55.32,ZT+3.75),(72,55.32,ZT+3.75),.3,"BrushedSteel")   # nobody steps off into the lower flight
#
IN_=lambda P,z0,z1,mt:[b.poly([(*q,z0),(*p,z0),(*p,z1),(*q,z1)],mt) for p,q in zip(P,P[1:]+P[:1])]
IN_([(-10,47),(72,47),(72,63),(-10,63)],13.2,ZT-9.05,"DeckTeal"); wellw(-10.3,62.6,72,63.2,DK,13.2); wellw(-10.3,47,-10,63,DK,13.2)      # shaft walls seen from inside; closed sides on 107
for z in (26,46,58):
    for x in (0,24,48): b.box(x-2,47.02,z,x+2,47.12,z+.6,"LightPanel","N") if False else b.box(x-2,47.05,z,x+2,47.35,z+.6,"LightPanel","")
b.box(56,46.2,DK+10.0,72,47,DK+11.2,"DeepBlue"); sign(b,"ROOFTOP  DECK",64,46.15,DK+10.2,.9,"SignWhite",-90)
# south end (tower frame west): the film theatre front; north end: murals
b.box(-78,-22,DK,-74,22,13.2,"DeepBlue","B"); b.box(-78.3,-9,DK,-77.9,9,DK+8,"PianoBlack","B"); sign(b,"MANHATTAN MAGIC",-78.35,0,DK+9,1.7,"FlowerYellow",180)
for y in (-9.6,9.6): b.box(-78.6,y-.5,DK,-77.8,y+.5,DK+8.6,"Brass","B")
for i in range(9): y=-20+5*i; b.lathe([(.22,DK+8.5),(.22,DK+8.8),(0,DK+8.9)],8,"SconceGlow",-78.5,y)
b.box(74,-38,DK,75,38,13.2,"DeckTeal","B"); sign(b,"TOP OF THE WORLD",75.1,0,DK+7.6,2.6,"SignWhite",0); 
for x0,h_ in [(-34+3.1*i,1.2+3.6*RU.random()) for i in range(22)]: b.box(75,x0,DK+1.2,75.08,x0+2.6,DK+1.2+h_,"DeepBlue","B")
for r,(x,y,yaw) in enumerate(((84,-20,90),(84,20,90),(-88,30,90),(-88,-30,90))): put(b,x,y,DK,yaw,[(-4,-.9,1.2,4,.9,1.5,"WhiteMetal",""),(-3.6,-.7,0,-3.2,.7,1.2,"WhiteMetal"),(3.2,-.7,0,3.6,.7,1.2,"WhiteMetal")])
for x,y in ((80,-60),(80,60),(-82,-60),(-82,60)): globe(x,y)
for r in (1,3):
    t,bx=side(r)
    for sg in (1,-1): loops(b,lambda u,o,v,t=t:(*t(u,25.5-o),DK+v),sg*34,sg)
for r in (0,2):
    t,bx=side(r)
    for sg in (1,-1): loops(b,lambda u,o,v,t=t:(*t(u,19.6-o),DK+v),sg*66,sg)
names(b,1,-42,42,33.5,("LITTLE ITALY","EAST SIDE","GREENWICH VILLAGE")); names(b,3,-46,-23,33.5,("HARLEM",)); names(b,3,23,46,33.5,("SOHO",))
b.out("SM_Up_Deck"); hqout("SM_Up_Deck")
# ---------- rooftop platform: z 0 = walking level. Ring as on the overhead photo; blue-grey floor, white picket rails, benches, viewers, glass screens (photos 1998-1999)
b=B(); RO,RI=84.,72.
def ringbox(o,i,z0,z1,mt,sk="B"):
    for x0,y0,x1,y1 in ((-o,-o,o,-i),(-o,i,o,o),(-o,-i,-i,i),(i,-i,o,i)): b.box(x0,y0,z0,x1,y1,z1,mt,sk)
ringbox(RO,RI,-.05,0,"DeckBlue","B"); ringbox(RO,RI,-1.3,-.05,"DarkMetal",""); b.box(52,62.8,-1.3,72,RI,0,"DeckBlue","")
for x in range(-78,79,13):
    for y in (-78,78): bar3(b,(x,y,-19),(x,y,-1.3),.7,"DarkMetal"); bar3(b,(y,x,-19),(y,x,-1.3),.7,"DarkMetal") if abs(x)<78 else None
def pick(p,q,h=3.6):
    d=math.dist(p,q); n=int(d/.42); ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d
    bar3(b,(*p,h),(*q,h),.42,"WhiteMetal",.16); bar3(b,(*p,.3),(*q,.3),.16,"WhiteMetal")
    for i in range(n): x,y=p[0]+ux*(i+.5)*d/n,p[1]+uy*(i+.5)*d/n; bar3(b,(x,y,.3),(x,y,h),.1,"WhiteMetal")
    for i in range(max(1,round(d/9))+1): k_=i/max(1,round(d/9)); x,y=p[0]+(q[0]-p[0])*k_,p[1]+(q[1]-p[1])*k_; bar3(b,(x,y,0),(x,y,h+.1),.36,"WhiteMetal")
o,i_=RO-.3,RI+.3
for P in (((-o,-o),(o,-o)),((o,-o),(o,o)),((o,o),(-o,o)),((-o,o),(-o,-o)),((-i_,-i_),(i_,-i_)),((i_,-i_),(i_,45.4)),((i_,64.6),(i_,i_)),((i_,i_),(71.7,i_)),((52,i_),(-i_,i_)),((-i_,i_),(-i_,-i_)),((52.3,63.4),(52.3,i_)),((71.7,63.4),(71.7,i_))): pick(*P)
def turned(r): c_,s_=[(1,0),(0,1),(-1,0),(0,-1)][r]; return lambda x,y:(x*c_-y*s_,x*s_+y*c_)
for r in range(4):
    t=turned(r)
    for x in range(-70,71,14):                               # coin-operated viewers along the outer rail
        p=t(x,-81.9)
        if hq("tower_viewer",*p,0,90*r-90): continue
        b.lathe([(.95,0),(1,.5),(.8,.6),(.22,.7),(.2,3.7),(.3,3.8)],14,"DarkMetal",*p); put(b,*p,3.8,90*r-90,[(-.9,-.75,0,.9,.75,1.05,"SpeakerGrille",""),(.9,-.55,.2,1.35,-.1,.75,"BrushedSteel",""),(.9,.1,.2,1.35,.55,.75,"BrushedSteel","")])
    for x in (-60,-32,-4,24,52):
        if (r==2 and x<-40) or (r==1 and x==52): continue        # hut and lift door
        p=t(x,-74.3); put(b,*p,0,90*r,[(-3.4,-.95+.4*k_,1.42,3.4,-.60+.4*k_,1.55,"DeckBench","") for k_ in range(5)]+[(u-.09,-.8,0,u+.09,.85,.14,"DarkMetal") for u in (-2.6,0,2.6)]+[(u-.09,-.85,1.28,u+.09,.9,1.42,"DarkMetal") for u in (-2.6,0,2.6)]+[(u-.09,-.12,.14,u+.09,.12,1.28,"DarkMetal") for u in (-2.6,0,2.6)])      # slats on steel feet
    for x in (-46,38):                                       # glass wind screens
        for a_,c_ in (((x-4,-73),(x-4,-77.5)),((x+4,-73),(x+4,-77.5)),((x-4,-73),(x+4,-73))): p,q=t(*a_),t(*c_); b.poly([(*p,.5),(*q,.5),(*q,7.4),(*p,7.4)],"ShopGlass"); [bar3(b,(*v,0),(*v,7.6),.22,"WhiteMetal") for v in (p,q)]; bar3(b,(*p,7.5),(*q,7.5),.22,"WhiteMetal"); bar3(b,(*p,.45),(*q,.45),.22,"WhiteMetal")
    p=t(-RO+1,-RO+1); b.lathe([(.16,0),(.16,8.2),(.8,8.4),(.6,8.7)],12,"DarkMetal",*p); b.lathe([(.6,8.7),(.65,9.1),(.62,10.6),(.3,11.2),(.3,11.5),(0,11.6)],14,"BeaconRed",*p)
# hut over the escalators
for x0,y0,x1,y1 in ((-2,45.6,72.4,47),(-2,63,52,64.4),(-3.4,45.6,-2,64.4),): b.box(x0,y0,-19 if x1<53 or y1<50 else -19,x1,y1,9.4,"RustMetal","T")
b.box(-2,46.9,-9.3,48,47.0,9.4,"RustMetal","TB"); b.box(52,63,8.0,72,64.4,9.4,"RustMetal","T"); cabwall(b,"y",73.4,45.6,64.4,0,9.4,"RustMetal",1,[51]); b.box(72,45.6,-19,73.4,64.4,0,"RustMetal","T"); quadwall(b,"y",72,54.8,64.4,0,9.4,"RustMetal",-1); b.box(66,47.1,0,72,54.8,9.0,"DeckTeal","BE")
for y0,y1 in ((45,55),(65,55)):
    P=[(-4,y0,9.4),(74,y0,9.4),(74,y1,14.4),(-4,y1,14.4)]; b.poly(P if y0<y1 else P[::-1],"RustMetal"); b.poly(P[::-1] if y0<y1 else P,"RustMetal")
for x in (-3.4,73.4): P=[(x,45.6,9.4),(x,64.4,9.4),(x,55,14.2)]; b.poly(P,"RustMetal"); b.poly(P[::-1],"RustMetal")
for x in (6,30,60): b.box(x-2,53,9.2,x+2,55,9.38,"LightPanel","T")
# antennas in the middle: lattice tower with drums, horn, whips; low fence round the roof edge
def lattice(x,y,z0,z1,w_,n):
    c4=[(-w_,-w_),(w_,-w_),(w_,w_),(-w_,w_)]
    for k_ in range(4):
        a_,c_=c4[k_],c4[(k_+1)%4]; bar3(b,(x+a_[0],y+a_[1],z0),(x+a_[0],y+a_[1],z1),.35,"DarkMetal")
        for i in range(n): u,v=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; bar3(b,(x+a_[0],y+a_[1],u),(x+c_[0],y+c_[1],v),.2,"DarkMetal"); bar3(b,(x+a_[0],y+a_[1],v),(x+c_[0],y+c_[1],v),.2,"DarkMetal")
def drum(x,y,z,r,yaw,mt="FrameWhite"):                       # shrouded dish: round shroud with a rim, domed cover, back cone and mounting
    N_=40; a=math.radians(yaw); u=Vector((math.cos(a),math.sin(a),0)); s=Vector((-u.y,u.x,0)); c0=Vector((x,y,z)); w=[s*math.cos(2*math.pi*k/N_)+Vector((0,0,math.sin(2*math.pi*k/N_))) for k in range(N_)]
    def ring(ra,oa,rb,ob,m,na,nb): [b.poly([tuple(c0+w[k]*ra+u*oa),tuple(c0+w[(k+1)%N_]*ra+u*oa),tuple(c0+w[(k+1)%N_]*rb+u*ob),tuple(c0+w[k]*rb+u*ob)][:4 if rb else 3],m,[tuple((w[k]*q[0]+u*q[1]).normalized()) for k,q in ((k,na),((k+1)%N_,na),((k+1)%N_,nb),(k,nb))][:4 if rb else 3]) for k in range(N_)]
    R_=(1,0); ring(r,0,r,r*1.1,"BrushedSteel",R_,R_); ring(r*1.03,r*1.0,r*1.03,r*1.12,"DarkMetal",R_,R_); ring(r*1.03,r*1.12,r*.97,r*1.12,"DarkMetal",(0,1),(0,1)); ring(r*.97,r*1.1,r*.6,r*1.2,mt,(.2,1),(.2,1)); ring(r*.6,r*1.2,0,r*1.24,mt,(.12,1),(0,1)); ring(r*.35,-r*.45,r,0,"SpeakerGrille",(.6,-.8),(.6,-.8)); ring(0.001,-r*.45,r*.35,-r*.45,"DarkMetal",(0,-1),(0,-1))
    for dz in (-.5,.5): bar3(b,tuple(c0+Vector((0,0,dz*r))-u*r*.1),tuple(c0-u*r*.8+Vector((0,0,dz*r))),.25,"DarkMetal")
    bar3(b,tuple(c0-u*r*.8+Vector((0,0,-r*1.2))),tuple(c0-u*r*.8+Vector((0,0,r*.8))),.4,"DarkMetal")
lattice(-28,20,-20,9,2.4,5); drum(-25,20,11,4.6,0); drum(-31,16,11,4.2,200); lattice(34,-30,-20,30,4.5,8); lattice(-34,-34,-20,4,2,4); drum(-34,-31,5,3.4,100,"AntennaRed")
for x,y,h_ in ((-28,22,34),(-26,18,30),(-31,21,26),(10,8,28),(20,-12,22),(-8,-24,26),(44,10,24)): bar3(b,(x,y,-20),(x,y,h_),.3,"PianoBlack")
b.box(-14,-14,-20,14,14,-9,"RustMetal","B"); [b.box(-44+8*k+.15,-8,-19.4,-36+8*k-.15,8,-12.4,"BrushedSteel","") for k in range(3)]; b.box(-44,-7.7,-20,-20,7.7,-19.3,"DarkMetal","B"); b.box(-44.1,-8.1,-12.45,-19.9,8.1,-12.2,"BrushedSteel","")   # cooling units with louvres and fans (ESTIMATE)
for k in range(3):
    b.lathe([(2.9,-12.2),(2.9,-11.2),(2.7,-11.2),(2.7,-11.9),(0,-11.9)],32,"DarkMetal",-40+8*k,0); [b.box(-43.4+8*k,min(e*8,e*8.12),-18.6+.42*n,-36.6+8*k,max(e*8,e*8.12),-18.4+.42*n,"SpeakerGrille","") for e in (1,-1) for n in range(13)]; [bar3(b,(-40+8*k-2.7*math.cos(q),-2.7*math.sin(q),-11.4),(-40+8*k+2.7*math.cos(q),2.7*math.sin(q),-11.4),.09,"BrushedSteel") for q in (0,.785,1.571,2.356)]
for r in range(4):
    t=turned(r)
    for x in range(-96,97,8): p=t(x,-98.6); bar3(b,(*p,-17.2),(*p,-9.5),.2,"BrushedSteel"); q=t(x,-100.4); bar3(b,(*p,-9.5),(*q,-7.8),.18,"BrushedSteel")
    for z,o2 in ((-15.5,98.6),(-13.5,98.6),(-11.5,98.6),(-9.6,98.6),(-8.7,99.5),(-7.8,100.4)): bar3(b,(*t(-o2,-o2),z),(*t(o2,-o2),z),.08,"BrushedSteel")
for i in range(39):                                            # standing seams of the sheet metal, eaves and gutters (ESTIMATE)
    x=-3+i*2; [b.box(x-.05,min(y,y+q),-19,x+.05,max(y,y+q),9.4,"RustMetal","TB") for y,q in ((45.6,-.13),(64.4,.13)) if not(y>60 and 51.9<x<72.1)]
    for y0,y1 in ((45.3,55),(64.7,55)): bar3(b,(x,y0,9.45),(x,y1,14.45),.1,"RustMetal",.13)
for y in range(47,64,2): b.box(-3.53,y-.05,-19,-3.4,y+.05,9.4+4.8*(1-abs(y-55)/9.4),"RustMetal","TB")
for y in (45.2,64.8): b.box(-4,y-.2,9.0,74,y+.2,9.5,"DarkMetal","")
b.box(-4,54.7,14.3,74,55.3,14.62,"RustMetal","")
for x0,x1,y,q in ((6,14,45.45,-1),(24,32,45.45,-1),(16,24,64.55,1)): b.box(x0,y-.12,3.6,x1,y+.12,7.4,"DarkMetal",""); [b.box(x0+.15,y+q*.1,3.75+.3*k,x1-.15,y+q*.24,3.87+.3*k,"RustMetal","") for k in range(12)]
for k in range(15): q=-14+k*2; [b.box(q-.05,min(e*14,e*14.13),-20,q+.05,max(e*14,e*14.13),-9,"RustMetal","TB") for e in (1,-1)]; [b.box(min(e*14,e*14.13),q-.05,-20,max(e*14,e*14.13),q+.05,-9,"RustMetal","TB") for e in (1,-1)]
b.box(-14.4,-14.4,-9.25,14.4,14.4,-8.95,"DarkMetal",""); b.box(-6,-5,-8.95,2,3,-5.4,"BrushedSteel","B"); b.lathe([(1.5,-5.4),(1.5,-4.9),(0,-4.9)],20,"DarkMetal",-2,-1); [b.box(5+4*k,-6,-8.95,6.6+4*k,-4.4,-7.4,"BrushedSteel","B") for k in range(2)]
b.out("SM_Up_Roofdeck",maxd=0); hqout("SM_Up_Roofdeck")
# ---------- lift cabs
for tw,st_,f_ in ((1,1,96),(1,2,100),(2,1,97)):
    for py in (555,673,795):
        for px,yw in ((613,0),(750,180)): cab(tw,st_,*C153(px,py),L.FL[f_],yw)
for tw,st_,f_,z_ in ((1,3,106,0),(1,4,107,2.),(2,2,107,2.)):
    for py in (728,824,918):
        for px,yw in ((1060,0),(1155,180)): cab(tw,st_,*C166(px,py),L.FL[f_]+z_,yw)
cab(2,3,73.4,51,L.DECK_TOP,0)
# ---------- place everything
t1=lambda n,f,z=0:place(n,*L.T1,L.FL[f]+z); t2=lambda n,f,z=0:place(n,*L.T2,L.FL[f]+z,90)
t1("SM_Up_Office",96); t1("SM_Up_Fit96",96); t1("SM_Up_Office",100); t1("SM_Up_Fit100",100); t1("SM_Up_Banquet",106); t1("SM_Up_Windows",107)
t2("SM_Up_Office",97); t2("SM_Up_Fit97",97); t2("SM_Up_Deck",107); place("SM_Up_Roofdeck",*L.T2,L.DECK_TOP,90)
for x,y,z in PLANTS: k_=(int(x)+int(y))%3; place(f"SM_Tree{k_}",*L.up(2,x,y),L.FL[107]+z,RU.uniform(0,360),.26)
def lit(t,f,k,z,P):
    for x,y in P: LT.append(dict(k=k,p=(*L.up(t,x,y),L.FL[f]+z)))
RING=[(x,s*76) for x in (-78,-26,26,78) for s in (1,-1)]+[(s*88,y) for y in (-24,24) for s in (1,-1)]
lit(1,96,"office",5.6,RING+[(-27,-8),(0,10)]); lit(1,100,"office",5.6,RING+[(-27,-8),(0,10)]); lit(2,97,"office",5.6,RING+[(-27,-8),(0,10)]); lit(1,106,"dine",5.5,RING+[(27,-8)])
lit(1,107,"dine",8.2,[(x,y) for x in (-78,-39,0,39,78) for y in (57,86)]+[(90,-20),(90,20),(-88,20),(-88,-25),(-50,-12),(-14,-14),(27,-8),(27,10),(-20,10)]); lit(1,107,"bar",9.5,[(44,-74),(14,-60),(74,-90),(84,-60),(12,-92),(-82,-84),(-50,-84),(-60,-62)])
lit(2,107,"deck",8,[(x,s*82) for x in (-78,-39,0,39,78) for s in (1,-1)]+[(s*88,y) for y in (-28,28) for s in (1,-1)]+[(27,-8),(27,10),(-20,10),(-44,56),(0,-55)]); lit(2,107,"deck",30,[(30,55),(-5,55)]); lit(2,107,"deck",55,[(30,55)])
LT.append(dict(k="spill",p=(*L.up(2,60,58),L.DECK_TOP+7)))
for x,y in ((-78,-78),(78,-78),(78,78),(-78,78),(0,-78),(0,78),(-78,0),(78,0)): LT.append(dict(k="spill",p=(*L.up(2,x,y),L.DECK_TOP+8)))
json.dump(SIT,open(os.path.join(OUT,"seats.json"),"w")); print("UPPER",{k:v["tris"] for k,v in STATS.items() if k.startswith("SM_Up")},"seats",len(SIT))
