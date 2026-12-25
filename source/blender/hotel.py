# Marriott World Trade Center (3 WTC), second survey (v0.6). Outline: structural plan FEMA 403 Fig 3-4 (26 ft bays), place: overhead photo Fig 1-9A and site map Fig 1-1. Facade levels, podium, street openings, stepped plaza extension: SOM 1979 elevations Figs 3-1, 3-2 at .505 and .48 ft per px (13 ft bays, 9 ft 6 in storeys).
# Rounded polished corners, dark slots, white roof, glass entrance pavilions, sign place: photos S32-S35. Skylight ribs: photo of 11/2000 from the project owner (S36).
# Lobby: 1996 photo (S26); the two banks of four lifts: plans Fig 3-3 and TR-076 (S27). Room depths, furniture, extension facade, depth of the pavilions and the sail sculpture are ESTIMATES.
# Local frame: s runs south along the slanted west front from its bend, t runs east into the building, z up from street level.
W0,W1=L.WTC3[5],L.WTC3[4]; hl=math.dist(W0,W1); hu=((W1[0]-W0[0])/hl,(W1[1]-W0[1])/hl); hn=(-hu[1],hu[0]); HYAW=math.degrees(math.atan2(hu[1],hu[0]))
hw=lambda s,t:(W0[0]+hu[0]*s+hn[0]*t,W0[1]+hu[1]*s+hn[1]*t); hloc=lambda p:((p[0]-W0[0])*hu[0]+(p[1]-W0[1])*hu[1],(p[0]-W0[0])*hn[0]+(p[1]-W0[1])*hn[1])
RH=random.Random(3003); rh=lambda:(RH.random(),RH.random(),RH.random()); TOP=L.H["WTC3"]; PIT,GLH,HEAD=9.5,6.1,228.2; Z2=L.PLAZA; REC=.25; RC_=5.0; SL0,SL1=239.0,243.5; TE=63.3
# ---------- outside
b=B(); P3=L.WTC3; RND={0,1,3,4}; PC=ccw(P3); ix=lambda p:min(range(6),key=lambda i:math.dist(P3[i],p))
def turn(k):                                                # corner k of the ccw outline: tangent length of the rounding
    a_,p,c_=PC[k-1],PC[k],PC[(k+1)%6]; d0=math.atan2(p[1]-a_[1],p[0]-a_[0]); d1=math.atan2(c_[1]-p[1],c_[0]-p[0]); th=(d1-d0+math.pi)%(2*math.pi)-math.pi; return (d0,th,RC_*math.tan(abs(th)/2) if ix(p) in RND else 0)
LV=[(TOP-6.2*i,TOP-6.2*(i+1)) for i in range(3)]+[(SL0,HEAD)]
for k in range(6):
    p,q=PC[k],PC[(k+1)%6]; full=math.dist(p,q); ux,uy=(q[0]-p[0])/full,(q[1]-p[1])/full; t0,t1=turn(k)[2],turn((k+1)%6)[2]; ln=full-t0-t1; p=(p[0]+ux*t0,p[1]+uy*t0); q=(p[0]+ux*ln,p[1]+uy*ln); nx,ny=uy,-ux
    at=lambda s,o,z:(p[0]+ux*s+nx*o,p[1]+uy*s+ny*o,z); nb=max(1,round(ln/13)); U=lambda s:s/ln*nb; sp,sq=hloc(p)[0],hloc(q)[0]; S=lambda v:(v-sp)/(sq-sp)*ln
    i0,i1=ix(PC[k]),ix(PC[(k+1)%6]); side={frozenset((0,1)):"N",frozenset((1,2)):"NE",frozenset((2,3)):"E",frozenset((3,4)):"S",frozenset((4,5)):"W",frozenset((5,0)):"NW"}[frozenset((i0,i1))]
    def qd(s0,s1,z0,z1,o,mt): b.poly([at(s0,o,z0),at(s1,o,z0),at(s1,o,z1),at(s0,o,z1)],mt,None,((U(s0),0),(U(s1),0),(U(s1),1),(U(s0),1)))
    def metal(z0,z1,n=1,s0=0,s1=None):
        for i in range(n): b.col=rh(); qd(s0,ln if s1 is None else s1,z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n,0,"HotelPanel")
    def strip(z0,z1,mt,s0=0,s1=None,panes=None,rec=REC):
        s1=ln if s1 is None else s1; b.col=rh(); kk=panes or 1; us=((0,0),(kk,0),(kk,1),(0,1)) if panes else ((U(s0),0),(U(s1),0),(U(s1),1),(U(s0),1)); b.poly([at(s0,-rec,z0),at(s1,-rec,z0),at(s1,-rec,z1),at(s0,-rec,z1)],mt,None,us)
        for v in ([at(s0,0,z0),at(s1,0,z0),at(s1,-rec,z0),at(s0,-rec,z0)],[at(s0,-rec,z1),at(s1,-rec,z1),at(s1,0,z1),at(s0,0,z1)],[at(s0,0,z0),at(s0,-rec,z0),at(s0,-rec,z1),at(s0,0,z1)],[at(s1,-rec,z0),at(s1,0,z0),at(s1,0,z1),at(s1,-rec,z1)]): b.poly(v,"HotelMetal")
    metal(SL1,TOP,3); metal(HEAD,SL0,1)
    for i in range(nb):                                     # row of dark slots under the parapet, one a bay
        a,c=ln*(i+.14)/nb,ln*(i+.86)/nb; qd(ln*i/nb,a,SL0,SL1,0,"HotelPanel"); qd(c,ln*(i+1)/nb,SL0,SL1,0,"HotelPanel"); strip(SL0,SL1,"Louvre",a,c,1,1.0)
    for r in range(18):
        z=HEAD-r*PIT; b0=z-GLH; b1=z-PIT if r<17 else 50.
        if side=="N": metal(b0,z); metal(b1,b0,1 if r<17 else 2)         # the north end has no windows on the drawing
        else: strip(b0,z,"HotelGlass"); metal(b1,b0,1 if r<17 else 2)
    strip(41,50,"DarkGlass",panes=nb*4); metal(35,41)
    if side=="W": strip(22.6,35,"LobbyGlass",17,199); [qd(s_-.12,s_+.12,22.6,35,-.1,"HotelMetal") for s_ in [17+182*i/42 for i in range(43)]]; strip(22.6,35,"DarkGlass",.1,17,5); strip(22.6,35,"DarkGlass",199,ln-.1,8); metal(21.6,22.6)
    elif side=="E":
        for a,c in ((-1e3,23),(53,59),(112,1e3)):
            qa,qb=sorted((max(0,min(ln,S(a))),max(0,min(ln,S(c))))); qd(qa,qb,22,35,0,"HotelPanel") if qb-qa>.1 else None
        for a in (23,53): s_=S(a); b.poly([at(s_,0,22),at(s_,-.6,22),at(s_,-.6,35),at(s_,0,35)],"HotelMetal"); b.poly([at(s_,0,22),at(s_,-.6,22),at(s_,-.6,35),at(s_,0,35)][::-1],"HotelMetal")
    else: strip(22.6,35,"DarkGlass",panes=nb*4); metal(21.6,22.6)
    if side=="N":                                            # the podium wall stays open where the corridor to 1 WTC goes through (x -130.3 to the end, up to its ceiling)
        b.col=(.5,.5,.5); xa,xb=at(-t0,-.05,0)[0],at(ln+t1,-.05,0)[0]; sx=lambda x:-t0+(ln+t1+t0)*(x-xa)/(xb-xa); (sl,sr)=sorted((sx(-130.3),sx(-114.9))); sl,sr=max(-t0,sl),min(ln+t1,sr)
        for u0,u1,z0_,z1_ in ((-t0,sl,0,21.7),(sr,ln+t1,0,21.7),(sl,sr,15.6,21.7)):
            if u1-u0>.01: b.poly([at(u0,-.05,z0_),at(u1,-.05,z0_),at(u1,-.05,z1_),at(u0,-.05,z1_)],"PlazaStone")
    elif side!="E": b.col=(.5,.5,.5); b.poly([at(-t0,-.05,0),at(ln+t1,-.05,0),at(ln+t1,-.05,21.7),at(-t0,-.05,21.7)],"PlazaStone") if side in "SN" else None
    d0,th,tl=turn(k); n=10                                   # rounded corner in polished sheet, from roof to plaza
    if tl:
        cx_,cy_=p[0]-nx*RC_,p[1]-ny*RC_; a1=math.atan2(ny,nx); a0=a1-th; arc=[(cx_+RC_*math.cos(a0+th*i/n),cy_+RC_*math.sin(a0+th*i/n)) for i in range(n+1)]
        zs=[TOP,SL1]+[HEAD-r*PIT for r in range(0,18)]+[50,35,21.6]
        for z1,z0 in zip(zs,zs[1:]):
            b.col=rh()
            for i in range(n): u,v=arc[i],arc[i+1]; m_=[(math.cos(a0+th*j/n),math.sin(a0+th*j/n),0) for j in (i,i+1)]; b.poly([(*u,z0),(*v,z0),(*v,z1),(*u,z1)],"HotelPanel",(m_[0][0]/2+m_[1][0]/2,m_[0][1]/2+m_[1][1]/2,0),((.05+.4*i/n,0),(.05+.4*(i+1)/n,0),(.05+.4*(i+1)/n,1),(.05+.4*i/n,1)))
        ROOF=globals().setdefault("ROOF_",[]); ROOF+=arc
    else: globals().setdefault("ROOF_",[]).append(PC[k])
rf=ROOF_; del ROOF_
RF=TOP-3.2; b.cap(rf,RF,"PaintWhite")                        # white roof sheet behind the parapet (aerial photo)
cxy=(sum(x for x,_ in rf)/len(rf),sum(y for _,y in rf)/len(rf))
for (x0,y0),(x1,y1) in zip(rf,rf[1:]+rf[:1]):
    l=math.dist((x0,y0),(x1,y1)); 
    if l<1e-3: continue
    o=(-(y1-y0)/l*.9,(x1-x0)/l*.9); b.poly([(x1+o[0],y1+o[1],RF),(x0+o[0],y0+o[1],RF),(x0+o[0],y0+o[1],TOP),(x1+o[0],y1+o[1],TOP)],"HotelMetal"); b.poly([(x0,y0,TOP),(x1,y1,TOP),(x1+o[0],y1+o[1],TOP),(x0+o[0],y0+o[1],TOP)],"HotelMetal")
def rbox(s0,t0,z0,s1,t1,z1,mt,cap=None):
    P_=[hw(s0,t0),hw(s1,t0),hw(s1,t1),hw(s0,t1)]; b.prism(P_,z0,z1,mt,cap or mt)
co=[hw(112.7,TE-.1),hw(142.1,TE-.1),hw(142.1,74.2),hw(112.7,74.2)]           # lift shaft standing out on the plaza side
zz=[22,35,41,50]+[HEAD-i*PIT for i in range(17,-1,-1)]+[SL1,TOP]
for z0,z1 in zip(zz,zz[1:]):
    b.col=rh()
    for p,q in edges(co): kk=max(1,round(math.dist(p,q)/13)); b.poly([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],"HotelPanel",None,((0,0),(kk,0),(kk,1),(0,1)))
b.cap(co,TOP,"PaintWhite"); rbox(116,40,RF,139,70,TOP+4,"HotelPanel","PaintWhite"); rbox(150,24,RF,166,44,RF+5,"DarkMetal"); rbox(60,24,RF,72,36,RF+4,"DarkMetal"); rbox(196,20,RF,205,42,RF+5,"DarkMetal")
# podium: stands 11 ft in front of the tower, 17 ft past it on the north, 5.5 ft on the south (elevations); its top is a planted terrace at plaza level
NWc=P3[0]; bend=lambda o:(W0[0]-o,W0[1]+o*math.tan(math.radians((90+HYAW)/2)))          # offset of the bend, both fronts moved out by o
nwp=(NWc[0]-11,NWc[1]+17); nep=(P3[1][0],NWc[1]+17); bd=bend(11); dS=(P3[4][1]-5.5-hw(0,-11)[1])/hu[1]; swp=hw(dS,-11); sep=(P3[3][0]+5.5/abs(hu[1])*hu[0],P3[4][1]-5.5); bdS=hloc(bd)[0]
def pw(p,q,z0,z1,mt="PlazaStone"): b.poly([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mt)
hpt=lambda s:hw(s,-11.); WG0,WG1=29.7,144.8; b.col=(.5,.5,.5)
pw((-130.3,nwp[1]),nwp,0,22); pw(nep,(-130.3,nwp[1]),15.6,22)          # open below the ceiling of the corridor to 1 WTC
nl=lambda d:(nwp[0],NWc[1]-d)                                # north part of the front, by distance south of the tower's corner
pw(nwp,nl(41.6),0,22); pw(nl(41.6),nl(73.8),13,22); pw(nl(73.8),bd,0,22)
g0,g1=nl(41.6),nl(73.8); rc_=lambda p:(p[0]+3,p[1]); pw(rc_(g0),rc_(g1),0,13,"DarkMetal"); pw(g0,rc_(g0),0,13); pw(rc_(g1),g1,0,13)
pw(bd,hpt(WG0),0,22); pw(hpt(WG1),swp,0,22)
B0,B1=(swp[0]+18+11,swp[1]),(swp[0]+68+11,swp[1])            # window of the bar on Liberty Street
pw(swp,B0,0,22); pw(B0,B1,15,22); pw(B1,sep,0,22) if sep[0]>B1[0] else None
u1=lambda p:(p[0],p[1]+1.2); b.poly([(*u1(B0),0),(*u1(B1),0),(*u1(B1),15),(*u1(B0),15)],"DarkGlass",None,((0,0),(12,0),(12,1),(0,1))); pw(B0,u1(B0),0,15); pw(u1(B1),B1,0,15)
for i in range(13): x=B0[0]+(B1[0]-B0[0])*i/12; b.box(x-.15,swp[1]+.9,0,x+.15,swp[1]+1.2,15,"HotelMetal","TB")
for z in (8.4,14.6): b.box(B0[0],swp[1]+.85,z,B1[0],swp[1]+1.2,z+.4,"HotelMetal")
b.poly([(*B0,15),(*u1(B0),15),(*u1(B1),15),(*B1,15)][::-1],"PlazaStone"); LT.append(dict(k="spill",p=((B0[0]+B1[0])/2,swp[1]-8,9)))
def flat(P_,z,mt): b.cap(P_,z,mt)
flat([nep,nwp,(nwp[0],NWc[1]),(NWc[0],NWc[1]),P3[1]],22,"PlazaStone"); flat([(nwp[0],NWc[1]),bd,W0,NWc],22,"PlazaStone"); flat([bd,hpt(WG0),hw(WG0,0),W0],22,"PlazaStone"); flat([hpt(WG1),swp,(P3[4][0],swp[1]),P3[4],hw(WG1,0)],22,"PlazaStone"); [pw(hw(s_,-11),hw(s_,0),0,22) if s_>90 else pw(hw(s_,0),hw(s_,-11),0,22) for s_ in (WG0,WG1)]; flat([(P3[4][0],swp[1]),sep,P3[3],P3[4]],22,"PlazaStone")
flat([(NWc[0],NWc[1]),(NWc[0]+6,NWc[1]),(NWc[0],NWc[1]-6)],22,"PlazaStone")
# white edge boxes on the podium front (drawn on the west and south elevations); planted, as in the aerial
lerp_=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
def edgebox(p,q,o=3.):
    l=math.dist(p,q); x_=(q[0]-p[0])/l,(q[1]-p[1])/l; n_=(x_[1],-x_[0]); f=lambda a,c:(p[0]+x_[0]*a+n_[0]*c,p[1]+x_[1]*a+n_[1]*c); b.prism([f(0,o),f(l,o),f(l,-2.5),f(0,-2.5)],20.5,24.5,"FrameWhite","Soil"); b.cap([f(0,o),f(l,o),f(l,-2.5),f(0,-2.5)],20.5,"FrameWhite",False)
    for i in range(int(l//11)): place("SM_Tree"+str(i%3),*f(5+i*11,.4),24.0,i*67,.15+.03*(i%3))
nwx=(-236.,nwp[1]); b.prism([nwx,nwp,bd],0,22,"PlazaStone"); edgebox(lerp_(nwx,bd,.12),bd);          # the base runs on along the slanted street up to 1 WTC (ground plan S42) edgebox(bd,hp(WG0-1)); edgebox(hp(WG1+1),hp(222)); edgebox((swp[0]+14,swp[1]),(sep[0],sep[1]))
# glass entrance pavilions of the 1990s: white square grid, lower one north, taller one over the doors (aerial photo); depth is an estimate
def beam(p,q,w_,h_,mt="FrameWhite"):                         # upright rectangular bar between two points
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); a=d.cross(Vector((0,0,1))); a=(a if a.length>1e-4 else Vector((1,0,0))).normalized()*w_/2; u=a.normalized().cross(d)*h_/2; v=[c+sx*a+sy*u for c in (p,q) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for f_ in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)): b.poly([v[i] for i in f_],mt)
W3=lambda s,t,z:(*hw(s,t),z)
def pavilion(s0,s1,t0,zb,zt,ns,nz,nt=2,open_=None,skip=()):
    sx=[s0+(s1-s0)*i/ns for i in range(ns+1)]; zs=[zb+(zt-zb)*i/nz for i in range(nz+1)]; ts=[t0+(0-t0)*i/nt for i in range(nt+1)]
    for i in range(ns):
        for z0,z1 in zip(zs,zs[1:]):
            if open_ and z1<=open_+.01: continue
            b.poly([W3(sx[i],t0,z0),W3(sx[i+1],t0,z0),W3(sx[i+1],t0,z1),W3(sx[i],t0,z1)],"SkyGlass")
        for c,d in zip(ts,ts[1:]): b.poly([W3(sx[i],c,zt),W3(sx[i+1],c,zt),W3(sx[i+1],d,zt),W3(sx[i],d,zt)],"SkyGlass")
    for s_ in (s0,s1):
        for c,d in zip(ts,ts[1:]):
            for z0,z1 in zip(zs,zs[1:]):
                if (s_,"low") in skip and z1<44.5: continue
                b.poly([W3(s_,c,z0),W3(s_,d,z0),W3(s_,d,z1),W3(s_,c,z1)],"SkyGlass")
        for z in zs[1:]: beam(W3(s_,t0,z),W3(s_,0,z),.32,.32)
        for c in ts: beam(W3(s_,c,zb),W3(s_,c,zt),.36,.36)
    for i,s_ in enumerate(sx):
        beam(W3(s_,t0,open_ if open_ and 0<i<ns else zb),W3(s_,t0,zt),.36,.36); beam(W3(s_,t0,zt),W3(s_,0,zt),.32,.32)
    for z in zs:
        if (open_ and z<open_-.01) or z<=zb: continue
        beam(W3(s0,t0,z),W3(s1,t0,z),.32,.32)
    for c in ts[1:]: beam(W3(s0,c,zt),W3(s1,c,zt),.32,.32)
# three sloping glass roofs over a white canopy, nine 13 ft bays, the middle three taller and further out: ground plan S42 (places, depths), street photos S42 (slopes, heights by eye)
WF=[WG0+(WG1-WG0)*i/9 for i in range(10)]
def wedge(i0,i1,to,zt,n=5):
    ti,zc=-10.,14.6; P=lambda s_,k:W3(s_,to+(ti-to)*k/n,zc+(zt-zc)*k/n)
    for i in range(i0,i1):
        a,c=WF[i],WF[i+1]; m_=(a+c)/2
        for k in range(n): b.poly([P(a,k),P(c,k),P(c,k+1),P(a,k+1)],"SkyGlass"); b.poly([P(a,k),P(c,k),P(c,k+1),P(a,k+1)][::-1],"SkyGlass"); beam(P(m_,k),P(m_,k+1),.2,.3)
        b.poly([W3(a,ti,zt),W3(c,ti,zt),W3(c,0,zt),W3(a,0,zt)],"HotelPanel"); b.poly([W3(a,ti,zt),W3(c,ti,zt),W3(c,0,zt),W3(a,0,zt)][::-1],"HotelCeiling")
    for i in range(i0,i1+1):
        beam(P(WF[i],0),P(WF[i],n),.55,1.1); beam(W3(WF[i],ti,zt),W3(WF[i],0,zt),.55,.9)
        x,y=hw(WF[i],-10.4); b.lathe([(1.0,0),(1.0,.8),(.8,.85),(.8,12.4)],20,"FrameWhite",x,y)
    for k in range(1,n+1): beam(P(WF[i0],k),P(WF[i1],k),.35,.45)
    for s_ in (WF[i0],WF[i1]):                               # glazed ends
        q=[W3(s_,to,zc),W3(s_,0,zc),W3(s_,0,zt),W3(s_,ti,zt)]; b.poly(q,"SkyGlass"); b.poly(q[::-1],"SkyGlass")
        for k in range(1,n): z=zc+(zt-zc)*k/n; beam(P(s_,k),W3(s_,0,z),.28,.35)
    sa,sc=WF[i0]-1.2,WF[i1]+1.2; te=to-1.4
    for (u,v) in (((sa,te),(sc,te)),((sc,te),(sc,-10.4)),((sa,-10.4),(sa,te))): b.poly([W3(*u,12.4),W3(*v,12.4),W3(*v,zc),W3(*u,zc)],"FrameWhite"); b.poly([W3(*u,12.4),W3(*v,12.4),W3(*v,zc),W3(*u,zc)][::-1],"FrameWhite")
    b.poly([W3(sa,te,12.4),W3(sa,-9.8,12.4),W3(sc,-9.8,12.4),W3(sc,te,12.4)],"HotelCeiling"); b.poly([W3(sa,te,zc),W3(sc,te,zc),W3(sc,to+.3,zc),W3(sa,to+.3,zc)],"FrameWhite")
    for i in range(i0,i1): x,y=hw((WF[i]+WF[i+1])/2,(te-10.4)/2); b.lathe([(0,12.36),(.7,12.36)],14,"HotelDownlight",x,y)
wedge(0,3,-21.8,35.); wedge(6,9,-21.8,35.); wedge(3,6,-28.,47.)
for i in (0,1,2,6,7,8):                                     # dark shop windows beside the doors
    a,c=WF[i],WF[i+1]; b.poly([W3(a,-9.8,.4),W3(c,-9.8,.4),W3(c,-9.8,12.4),W3(a,-9.8,12.4)],"LobbyGlass"); [beam(W3(a,-9.8,z),W3(c,-9.8,z),.3,.35,"DarkMetal") for z in (.3,8.2,12.2)]; [beam(W3(a+(c-a)*k/3,-9.8,0),W3(a+(c-a)*k/3,-9.8,12.4),.25,.3,"DarkMetal") for k in (1,2)]
for s_ in (170,196):                                        # square windows with a ring, south of the entrance
    b.poly([W3(s_-5,-11.05,5),W3(s_+5,-11.05,5),W3(s_+5,-11.05,15),W3(s_-5,-11.05,15)],"DarkGlass"); [beam(W3(s_-5,-11.1,z),W3(s_+5,-11.1,z),.35,.35,"DarkMetal") for z in (5,15)]; [beam(W3(s_+d,-11.1,5),W3(s_+d,-11.1,15),.35,.35,"DarkMetal") for d in (-5,5)]
    for k in range(24): a0,a1=2*math.pi*k/24,2*math.pi*(k+1)/24; beam(W3(s_+3.4*math.cos(a0),-11.15,10+3.4*math.sin(a0)),W3(s_+3.4*math.cos(a1),-11.15,10+3.4*math.sin(a1)),.3,.5,"BrushedSteel")
for i,cl in enumerate(("SignRed","FabricTeal","FrameWhite","SignRed")):      # slanting flag poles on the north wall
    s_=4+i*6.4; p,q=W3(s_,-11,13),W3(s_,-21,20.5); beam(p,q,.22,.22,"BrushedSteel"); f_=[Vector(q),Vector(p).lerp(Vector(q),.45),Vector(p).lerp(Vector(q),.5)+Vector((0,0,-4.6)),Vector(q)+Vector((0,0,-5.2))]; b.poly([tuple(v) for v in f_],cl); b.poly([tuple(v) for v in f_[::-1]],cl)
for s0,s1 in ((13,31),(158,215)): rbox(s0,-9,38.6,s1,0,40.6,"HotelPanel","PaintWhite"); b.cap([hw(s0,-9),hw(s1,-9),hw(s1,0),hw(s0,0)],38.6,"HotelPanel",False)       # sunlit white shelf seen in the aerial
# plaza extension: stepped mass south of the lifts, low part with the skylight to the north (east elevation); outside finish is an ESTIMATE. White rounded top edge: forum description, photo S33
def block(s0,s1,t0,t1,z0,z1,r=2.,cap_="PaintWhite",walls=True,hole=None):
    ring_=lambda o,z:[(*hw(s,t),z) for s,t in ((s0+o,t0),(s1-o,t0),(s1-o,t1-o),(s0+o,t1-o))]
    zs=[z0]+[z for z in (35,41,50,59) if z0<z<z1-r-2]+[z1-r]
    for a,c in zip(zs,zs[1:]) if walls else ():
        b.col=rh(); A_,C_=ring_(0,a),ring_(0,c)
        for i in (1,2,3): j=(i+1)%4; kk=max(1,round(math.dist(A_[i],A_[j])/13)); b.poly([A_[i],A_[j],C_[j],C_[i]],"HotelPanel",None,((0,0),(kk,0),(kk,1),(0,1)))
    b.col=rh(); pr=[(r*(1-math.cos(math.radians(a))),z1-r+r*math.sin(math.radians(a))) for a in range(0,91,15)]
    for (o0,a),(o1,c) in zip(pr,pr[1:]):
        A_,C_=ring_(o0,a),ring_(o1,c)
        for i in (1,2,3): j=(i+1)%4; b.poly([A_[i],A_[j],C_[j],C_[i]],"FrameWhite")
    P_=[p[:2] for p in ring_(r,z1)]; holed(P_,[hole] if hole else [],z1,cap_,True) if hole else b.cap(P_,z1,cap_)
block(142.1,239,TE-.1,110,0,59.5); block(181,218,TE-.1,104,59.5,68); block(112,142.1,74.1,106,22,49)
for s0,s1,t_ in ((146,235,110.02),(114,140,106.02)):            # window band facing the plaza (estimate)
    n=round((s1-s0)/3.25); b.col=rh(); b.poly([W3(s0,t_,25),W3(s1,t_,25),W3(s1,t_,33),W3(s0,t_,33)][::-1],"DarkGlass",None,((n,0),(0,0),(0,1),(n,1))[::1]); [b.poly([W3(s0+(s1-s0)*i/n-.1,t_+.03,25),W3(s0+(s1-s0)*i/n+.1,t_+.03,25),W3(s0+(s1-s0)*i/n+.1,t_+.03,33),W3(s0+(s1-s0)*i/n-.1,t_+.03,33)][::-1],"HotelMetal") for i in range(n+1)]
DS,DT,DR=85.5,83.,14.; block(59,112,TE-.1,102,22,41,2,"PaintWhite",False,[hw(DS+DR*math.cos(math.radians(a)),DT+DR*math.sin(math.radians(a))) for a in range(0,360,5)])
b.out("SM_WTC3"); place("SM_WTC3")
b=B(); text(b,"Marriott",199,-.35,246.2,9.0,"SignRed"); b.lathe([(0,0),(3.0,0)],36,"SignRed"); n_=len(b.v)-36*3
for i in range(n_,len(b.v)): x,y,z=b.v[i]; b.v[i]=(176.6+y,-.35,249.2+x)
b.out("SM_WTC3_Sign",collide=False); place("SM_WTC3_Sign",*W0,0,HYAW)
hw=lambda s,t:(W0[0]+hu[0]*(s+L.HOTEL_IN)+hn[0]*t,W0[1]+hu[1]*(s+L.HOTEL_IN)+hn[1]*t)      # from here on: the rooms' own frame, HOTEL_IN further along
GH0,GH1,GHT=50.,103.,102.; EN0,EN1=62.,103.
# ---------- inside (local frame)
b=B(); b.col=(.5,.5,.5); RI_,RO_,NS=10.4,17.5,36; CZ=34.4; rad=math.radians
HYB=-HYAW
def Q(px,py): X=(px-400)/3.118+L.T1[0]; Y=L.T1[1]-L.T_REF/2-(py-67)/3.118; d=(X-W0[0],Y-W0[1]); return (d[0]*hu[0]+d[1]*hu[1]-L.HOTEL_IN,d[0]*hn[0]+d[1]*hn[1])      # ground plan S42, px to room frame
QA=lambda ax,ay:Q(ax/3+100,ay/3+560); HCS,HCT=CS,CT=Q(282.3,648.3); cp=lambda r,a:(CS+r*math.cos(rad(a)),CT+r*math.sin(rad(a))); TA,TB=98+HYB,293+HYB
_c=[QA(*p) for p in ((545,175),(553,210),(535,222),(520,250),(518,275),(530,300),(555,318),(590,320),(605,355),(640,362),(680,378),(712,398),(738,435),(750,480),(757,540),(750,600),(737,645),(725,690),(722,790),(706,823),(680,850),(650,864),(612,877))]
HV=[(CS-RO_-1.2,.62),(CS-RO_-1.2,cp(RO_+.45,TA)[1]),cp(RO_+.45,TA),cp(RI_-.45,TA)]+_c+[(_c[-1][0]+.5,.62)]; HVS=(4,3+len(_c)); HVN=-1; print("stair centre",HCS,HCT,"void",[tuple(round(v,1) for v in q) for q in HV])
def quad2(p,m_): b.poly(p,m_); b.poly(p[::-1],m_)
FL2=[(8,.5),(190,.5),(190,59.2),(125,59.2),(125,72),(112,72),(112,59.2),(GH1,59.2),(GH1,GHT),(GH0,GHT),(GH0,59.2),(44,59.2),(44,63.2),(14,63.2),(14,59.2),(8,59.2)]   # lift hall, cafe, window bay
holed(FL2,[HV],Z2,"HotelMarble",True); b.cap([(8,.5),(190,.5),(190,59.2),(125,59.2),(125,72),(112,72),(112,59.2),(GH1,59.2),(GH1,63.4),(GH0,63.4),(GH0,59.2),(44,59.2),(44,63.2),(14,63.2),(14,59.2),(8,59.2)],CZ,"HotelCeiling",False)
b.cap([(-20,-29),(215,-19),(215,-11),(-20,-11)],.03,"Sidewalk")
b.box(WG0-9,-10.6,0,WG1-9,.8,.05,"HotelMarble","B")
# walls, lower level
def panelwall(x0,y0,x1,y1,z0,z1,mt="HotelWall",wood=0):      # wall seen from its left side going from first to second point
    n=max(1,round(math.dist((x0,y0),(x1,y1))/6)); 
    for i in range(n):
        p=(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n); q=(x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*(i+1)/n); b.col=rh(); zw=z0+wood
        if wood: b.poly([(*q,z0),(*p,z0),(*p,zw),(*q,zw)],"HotelWood",None,((0,0),(1,0),(1,wood*FT),(0,wood*FT)))
        b.poly([(*q,zw),(*p,zw),(*p,z1),(*q,z1)],mt)
def liftbank(z0,z1,yb_):                                     # two banks of four facing each other across a hall (plans Fig 3-3 and TR-076)
    for q in ((112,38,104,38),(133,38,125,38),(104,38,104,yb_),(133,yb_,133,38),(112,72,112,38),(125,38,125,72),(125,72,112,72)): panelwall(*q,z0,z1,wood=3.4)
    for x,sg in ((112,1),(125,-1)):
        for i in range(4):
            y=42.2+i*8.3; f=lambda a,c,o0,o1,za,zb,mt: b.box(x+sg*o0,y+a,z0+za,x+sg*o1,y+c,z0+zb,mt,"B"); f(-2.6,2.6,0,.18,0,8.6,"DarkGranite"); f(-1.9,-.02,.18,.24,.03,7.8,"Brass"); f(.02,1.9,.18,.24,.03,7.8,"Brass"); f(-.35,.35,.18,.32,8.05,8.35,"SconceGlow")
# walls, upper level
panelwall(8,59.2,8,.5,Z2,CZ,wood=3.4); panelwall(190,.5,190,59.2,Z2,CZ,wood=3.4); panelwall(14,59.2,8,59.2,Z2,CZ,wood=3.4); panelwall(GH0,59.2,44,59.2,Z2,CZ,wood=3.4); panelwall(190,59.2,133,59.2,Z2,CZ,wood=3.4); panelwall(104,59.2,GH1,59.2,Z2,CZ,wood=3.4); panelwall(8,.5,190,.5,Z2,Z2+.7,"HotelWood"); liftbank(Z2,CZ,59.2)
b.poly([(14,63.1,Z2),(44,63.1,Z2),(44,63.1,CZ),(14,63.1,CZ)],"LobbyGlass")
for x0,y0,x1,y1 in ((14,63.2,14,59.2),(44,59.2,44,63.2),(GH0,63.3,GH0,59.2),(GH1,59.2,GH1,63.3)): panelwall(x0,y0,x1,y1,Z2,CZ)
for i in range(6): b.box(14+6*i-.12,62.9,Z2,14+6*i+.12,63.3,CZ,"HotelMetal","TB")
# round void: fascia with a bronze band, glass rail with brass handrail
def ringwall(r,z0,z1,a0,a1,mt,n=60,inward=True):
    for i in range(n):
        u,v=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; p=[(*cp(r,u),z0),(*cp(r,v),z0),(*cp(r,v),z1),(*cp(r,u),z1)]; b.poly(p[::-1] if inward else p,mt)
def rod(p,q,r,mt,n=8):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.orthogonal().normalized(); w_=d.cross(u)
    for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; o=lambda a:u*math.cos(a)*r+w_*math.sin(a)*r; b.poly([p+o(a0),p+o(a1),q+o(a1),q+o(a0)],mt)
def glassrail(P,h=3.35,post=5):                              # P: points on the floor line
    for k,(p,q) in enumerate(zip(P,P[1:])):
        quad2([(p[0],p[1],p[2]+.25),(q[0],q[1],q[2]+.25),(q[0],q[1],q[2]+h-.25),(p[0],p[1],p[2]+h-.25)],"ShopGlass"); rod((p[0],p[1],p[2]+h),(q[0],q[1],q[2]+h),.12,"Brass")
        if k%post==0: rod(p,(p[0],p[1],p[2]+h),.07,"Brass",6)
    p=P[-1]; rod(p,(p[0],p[1],p[2]+h),.07,"Brass",6)
glassrail([(*p,Z2) for p in HV[1:3]]); glassrail([(*p,Z2) for p in HV[3:]],post=3)
for p,q in zip(HV,HV[1:]): p_=[(*p,20.5),(*q,20.5),(*q,Z2),(*p,Z2)]; quad2(p_,"HotelWall")
# curved stair of the ground plan: 18 risers, landing on the west side, 18 risers
AN=[TB-(TB-(218+HYB))*k/18 for k in range(19)]; AN2=[188+HYB-(188+HYB-TA)*k/17 for k in range(18)]; rise=Z2/NS; TR_=[(AN[k],AN[k+1],(k+1)*rise) for k in range(17)]+[(AN[17],AN2[0],18*rise)]+[(AN2[k],AN2[k+1],(19+k)*rise) for k in range(17)]
for a0,a1,z in TR_:
    land=a0-a1>12; lo0,lo1=max(0,z-rise-1.1),max(0,(z-rise if land else z)-1.1); nn_=6 if land else 1
    for j in range(nn_):
        u,v=a0+(a1-a0)*j/nn_,a0+(a1-a0)*(j+1)/nn_; A,B_,C,D=cp(RI_,u),cp(RO_,u),cp(RO_,v),cp(RI_,v)
        b.poly([(*A,z),(*D,z),(*C,z),(*B_,z)],"StairStone"); b.poly([(*A,lo0),(*B_,lo0),(*C,lo1),(*D,lo1)],"HotelWall")
        if j==0: b.poly([(*B_,z-rise),(*A,z-rise),(*A,z),(*B_,z)][::-1],"StairStone")
        for r in (RI_-.22,RI_,RO_,RO_+.22): p,q=cp(r,u),cp(r,v); quad2([(*p,lo0),(*q,lo1),(*q,lo1+2.35),(*p,lo0+2.35)],"HotelWall")
        for r0 in (RI_-.22,RO_): p=[(*cp(r0,u),lo0+2.35),(*cp(r0,v),lo1+2.35),(*cp(r0+.22,v),lo1+2.35),(*cp(r0+.22,u),lo0+2.35)]; quad2(p,"HotelWall")
for r in (RI_-.11,RO_+.11): glassrail([(*cp(r,TB),.35)]+[(*cp(r,a1),z+.1) for a0,a1,z in TR_],3.2,5)
# floor inlays, carpets
def disc(r0,r1,z,mt,n=72,a0=0,a1=360,c=(CS,CT)):
    for i in range(n):
        u,v=rad(a0+(a1-a0)*i/n),rad(a0+(a1-a0)*(i+1)/n); q=lambda r,a:(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z); b.poly([q(r0,u),q(r1,u),q(r1,v),q(r0,v)] if r0 else [(c[0],c[1],z),q(r1,u),q(r1,v)],mt)
for x0,y0,x1,y1,z in ((118,6,186,37,Z2),(-4+12,8,13,48,Z2)): b.box(x0,y0,z,x1,y1,z+.03,"HotelCarpet","B"); 
# columns on the published 26 ft by 18.8/22.5/18.8 ft grid; the two inside the void are left out
sc_=lambda x,y,z,ang:[b.lathe([(0,z+i*.62),(.62,z+i*.62+.05),(.8,z+i*.62+.22),(.62,z+i*.62+.36),(0,z+i*.62+.4)],16,"SconceGlow",x+1.95*math.cos(rad(ang)),y+1.95*math.sin(rad(ang))) for i in range(5)]
def column(x,y,z0,z1,r=1.5): b.lathe([(r+.12,z0),(r+.12,z0+.7),(r,z0+.75)],28,"DarkGranite",x,y); b.lathe([(r,z0+.75),(r,z1)],28,"HotelWall",x,y)
for s in (19.5,45.5,71.5,97.5,123.5,149.5,175.5):
    for t in (20.8,43.3):
        inv=103<s<134 and t>36
        if not inv: column(s,t,Z2,CZ); sc_(s,t,Z2+6.4,90 if t<30 else -90)
# golden sails (original design; the real sculpture is only known from a written description)
SZ=Z2; b.lathe([(4.2,SZ),(4.2,SZ+1.3),(4,SZ+1.4),(0,SZ+1.4)],40,"DarkGranite",96,30)
def sail(x,y,z,h,w_,yaw,belly,lean):
    c,s=math.cos(rad(yaw)),math.sin(rad(yaw)); N=12
    def P(i,j): u=i/N; v=j/N; wd=w_*(1-v)**1.15; a=u*wd; o=belly*math.sin(math.pi*u)*math.sin(math.pi*min(1,v*.9+.08)); X=a+lean*v; return (x+X*c-o*s,y+X*s+o*c,z+h*v+.9*u*(1-v))
    for i in range(N):
        for j in range(N): p=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; quad2(p if j<N-1 else p[:3],"Brass")
    rod((x-.05*c,y-.05*s,z-.6),(x+lean*c,y+lean*s,z+h+.3),.07,"Brass")
for a in ((121.6,26.2,2.2,13.5,4.2,8,1.1,.5),(123.2,27.6,2.0,15.6,4.6,-14,1.3,.3),(124.6,25.6,2.2,11.5,3.7,20,.9,.6),(125.2,28.6,2.0,9.4,3.2,-34,.9,.5),(121.4,28.8,2.0,8.2,2.6,40,.7,.3)): sail(a[0]-28,a[1]+3,a[2]+SZ,min(a[3],9.6),*a[4:])
# ---------- furniture
def sofa(x,y,z,w_,yaw,mt="FabricTeal"):
    if HQI: hq("lounge_sofa_"+("brown" if mt=="FabricTeal" else "mauve"),x,y,z,yaw-90) if w_>4 else hp("modern_arm_chair_01",x,y,z,yaw-90); return
    c,s=math.cos(rad(yaw)),math.sin(rad(yaw)); T_=lambda q:(x+q[0]*c-q[1]*s,y+q[0]*s+q[1]*c,z+q[2])
    def bx(x0,y0,z0,x1,y1,z1,m_):
        v=[T_((a,d,e_)) for e_ in (z0,z1) for a,d in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        for f_ in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)): b.poly([v[i] for i in f_],m_)
    h=w_/2; bx(-h,-1.4,.25,h,1.4,1.1,mt); bx(-h+.45,-1.35,1.1,h-.45,.8,1.45,mt); bx(-h,.8,1.1,h,1.4,2.7,mt); bx(-h,-1.4,1.1,-h+.45,.8,2.05,mt); bx(h-.45,-1.4,1.1,h,.8,2.05,mt); bx(-h+.1,-1.2,0,h-.1,1.2,.25,"DarkMetal")
def lowtable(x,y,z): hp("coffee_table_round_01",x,y,z,x*31+y*17) if HQI else lowtable0(x,y,z)
def lowtable0(x,y,z): b.lathe([(1.55,1.35),(1.6,1.4),(1.6,1.48),(0,1.48)],28,"DarkGranite",x,y) if z==0 else b.lathe([(1.55,z+1.35),(1.6,z+1.4),(1.6,z+1.48),(0,z+1.48)],28,"DarkGranite",x,y); b.lathe([(.9,z),(.9,z+.1),(.12,z+.2),(.12,z+1.35)],16,"Brass",x,y)
for x,y in ((134,14),(134,32),(170,14),(170,32),(34,46),(58,46),(8.5+11,46) if False else (82,48)): sofa(x,y+4.2,Z2,6.4,0); sofa(x,y-4.2,Z2,6.4,180); sofa(x-5.2,y,Z2,3,90,"FabricRose"); sofa(x+5.2,y,Z2,3,-90,"FabricRose"); lowtable(x,y,Z2)
# grand piano by the void
pc=(152,26); HQB.append(("SM_HQ_grand_piano",*pc,Z2,0,False)) if HQI else None
if not HQI:
    pl=[(-2.4,-2.4),(2.4,-2.4),(2.4,.6),(1.9,2.4),(.9,3.2),(.2,4.4),(-1.0,5.0),(-2.1,4.6),(-2.4,3.4)]; P_=[(pc[0]+x,pc[1]+y) for x,y in pl]; b.prism(P_,Z2+2.2,Z2+3.2,"PianoBlack"); b.cap(P_,Z2+2.2,"PianoBlack",False); b.box(pc[0]-2.4,pc[1]-3.1,Z2+2.1,pc[0]+2.4,pc[1]-2.4,Z2+2.45,"PianoBlack"); b.box(pc[0]-2.1,pc[1]-3.0,Z2+2.45,pc[0]+2.1,pc[1]-2.5,Z2+2.5,"PylonWhite")
    for x,y in ((-1.9,-1.8),(1.9,-1.8),(-1.2,3.9)): b.lathe([(.12,Z2),(.24,Z2+2.2)],10,"PianoBlack",pc[0]+x,pc[1]+y)
    ld=[(x+pc[0]+2.35,y+pc[1]) for x,y in pl]; quad2([(pc[0]-2.4+(x+2.4)*.45,pc[1]+y,Z2+3.2+(x+2.4)*.86) for x,y in pl],"PianoBlack"); b.box(pc[0]-1.2,pc[1]-5.2,Z2+1.35,pc[0]+1.2,pc[1]-4.2,Z2+1.6,"PianoBlack")
    for x,y in ((-1.1,-5.1),(1,-5.1),(-1.1,-4.35),(1,-4.35)): b.box(pc[0]+x,pc[1]+y,Z2,pc[0]+x+.1,pc[1]+y+.1,Z2+1.35,"PianoBlack")
# ceiling lights
for x in range(14,190,10):
    for y in (8,29,51):
        if y>40 and (102<x<112.5 or 124.5<x<135): continue
        b.lathe([(0,CZ-.03),(.42,CZ-.03)],10,"HotelDownlight",x,y)
# ---------- cafe in the plaza extension, under the dark skylight. Dome: eight ribs from one hub, one eight-sided ring, round opening (photo of 11/2000). Its place over the room and its 28 ft width are ESTIMATES
DS_,DT_=DS-L.HOTEL_IN,DT; ZR,ZC=41.,39.; dp=lambda r,a,z:(DS_+r*math.cos(rad(a)),DT_+r*math.sin(rad(a)),z); hole=[dp(DR,a,0)[:2] for a in range(0,360,5)]
holed([(GH0,63.3),(GH1,63.3),(GH1,GHT-.4),(GH0,GHT-.4)],[hole],ZC,"HotelCeiling",False)
for i in range(72): u,v=i*5,(i+1)*5; b.poly([dp(DR,v,ZC),dp(DR,u,ZC),dp(DR,u,ZR+.9),dp(DR,v,ZR+.9)][::-1],"DarkMetal"); b.poly([dp(DR+.7,u,ZR),dp(DR+.7,v,ZR),dp(DR+.7,v,ZR+.9),dp(DR+.7,u,ZR+.9)],"DarkMetal"); b.poly([dp(DR,u,ZR+.9),dp(DR+.7,u,ZR+.9),dp(DR+.7,v,ZR+.9),dp(DR,v,ZR+.9)],"DarkMetal")
HUB=dp(0,0,ZR+6.2); r1_,z1_=7.2,ZR+4.7; ph=11.
def bar(p,q,w_=.55,h_=.7): beam(p,q,w_,h_,"DarkMetal")
for k in range(8):
    a0,a1=ph+45*k,ph+45*(k+1); n0,n1=dp(r1_,a0,z1_),dp(r1_,a1,z1_); e0,e1=dp(DR,a0,ZR+.9),dp(DR,a1,ZR+.9); bar(HUB,n0); bar(n0,n1,.5,.6); bar(n0,e0)
    b.poly([HUB,n0,n1],"SkyGlass"); arc=[dp(DR,a0+45*j/6,ZR+.9) for j in range(7)]; md=3
    for j in range(6): b.poly([n0 if j<md else n1,arc[j],arc[j+1]],"SkyGlass")
    b.poly([n0,arc[md],n1],"SkyGlass")
b.lathe([(0,HUB[2]-.5),(.7,HUB[2]-.45),(.7,HUB[2]+.2),(0,HUB[2]+.3)],16,"DarkMetal",HUB[0],HUB[1])
# walls: glass to the plaza between white posts, two pairs of doors; clear glass on the north side
def gwall(p0,p1,n,doors=(),yaw=0):
    for i in range(n):
        A_=tuple(p0[j]+(p1[j]-p0[j])*i/n for j in (0,1)); C_=tuple(p0[j]+(p1[j]-p0[j])*(i+1)/n for j in (0,1)); z0=30.4 if i in doors else 22.4
        b.poly([(*A_,z0),(*C_,z0),(*C_,36),(*A_,36)],"SkyGlass"); beam((*A_,22),(*A_,36),.4,.5)
        if i in doors: place("SM_SwingDoors",*hw((A_[0]+C_[0])/2,(A_[1]+C_[1])/2),Z2,HYAW+yaw)
        else: beam((*A_,22.2),(*C_,22.2),.4,.4)
        beam((*A_,30.4),(*C_,30.4),.35,.35)
    beam((*p1,22),(*p1,36),.4,.5)
gwall((GH0+.3,GHT-.3),(GH1-.3,GHT-.3),8,(2,5),180); gwall((GH0+.3,63.3),(GH0+.3,GHT-.3),5)
b.col=rh(); b.box(GH0,GHT-.5,36,GH1,GHT,39.1,"HotelPanel","T"); b.box(GH0,63.3,36,GH0+.5,GHT,39.1,"HotelPanel","T"); b.box(GH1-.5,63.3,22,GH1,GHT,39.1,"HotelWall","T"); b.box(GH0,58.9,CZ-.4,GH1,63.5,ZC+.1,"HotelWall","T")
for i in range(1,5): column(GH0+i*(GH1-GH0)/5,60.5,Z2,CZ,1.1)
for x,y in ((58,72),(58,94),(95,72),(95,94),(76.5,67),(76.5,99)): b.lathe([(0,34.2),(1.0,34.3),(1.15,34.9),(1.0,35.5),(0,35.6)],22,"SconceGlow",x,y); rod((x,y,35.5),(x,y,ZC),.04,"Brass",5)
for x in range(54,102,8):
    for y in (68,78,88,98):
        if math.dist((x,y),(DS_,DT_))>DR+1: b.lathe([(0,ZC-.03),(.42,ZC-.03)],10,"HotelDownlight",x,y)
b.out("SM_HotelLobby",True); place("SM_HotelLobby",*hw(0,0),0,HYAW)
b=B(); b.lathe([(1.5,2.4),(1.55,2.46),(0,2.46)],28,"FabricWhite"); b.lathe([(1.62,1.35),(1.52,2.44)],28,"FabricWhite"); b.lathe([(.8,0),(.8,.1),(.12,.2),(.12,2.4)],14,"DarkMetal"); b.lathe([(.12,2.46),(.16,2.8),(.1,2.95)],10,"SconceGlow")
for i in range(4): a=rad(45+90*i); chair(b,2.45*math.cos(a),2.45*math.sin(a),45+90*i+90)
b.out("SM_HotelTable")
if HQI:                                                       # laid tables and armchairs in the greenhouse
    for i,(x,y) in enumerate(L.HOTEL_TABLES):
        hq("dining_table4",x,y,Z2,i*17); [hq("dining_armchair_mauve",x+2.75*math.cos(rad(45+90*k+i*17)),y+2.75*math.sin(rad(45+90*k+i*17)),Z2,225+90*k+i*17) for k in range(4)]
hqout("@hotel1")
HT=L.HOTEL_TABLES
for i,(x,y) in enumerate(HT if not HQI else []): place("SM_HotelTable",*hw(x,y),Z2,HYAW+i*17)
for i,(x,y,z,k) in enumerate(((GH0+3,99,Z2,.40),(GH1-3,99,Z2,.40),(GH0+3,65.5,Z2,.34),(GH1-3,65.5,Z2,.34),(112,6,Z2,.26),(66,52,Z2,.26))): place("SM_PlanterSmall",*hw(x,y),z); place(f"SM_Tree{i%3}",*hw(x,y),z+1.6,i*50,k*.62)
for x,y,z in [(x,30,30) for x in (12,120,145,172)]+[(45,44,30),(82,40,30),(70,10,30)]: LT.append(dict(k="hotel",p=(*hw(x,y),z)))
for x,y in ((58,74),(76.5,84),(95,94)): LT.append(dict(k="green",p=(*hw(x,y),37)))
LT.append(dict(k="hotel",p=(*hw(118.5,56),27)))
LT.append(dict(k="spill",p=(*hw(82.5,-7),22)))
for x in (66,82,99): LT.append(dict(k="spill",p=(*hw(x,-19),11)))
