# Marriott, street level (v1.0). Walls, doors, stair, columns, elevators, ballroom and bar follow the late ground-floor plan of the World Trade Center (S42, 3.118 px per ft, fitted on the 207 ft tower face).
# Look of the rooms: visitor photos of 1996 to 2001 (S42). ESTIMATES: ceiling heights, lamps, furniture, fountain size, back rooms. Runs after hotel.py and upper.py; room frame of hotel.py (hw).
S42=3.118
def Q(px,py): X=(px-400)/S42+L.T1[0]; Y=L.T1[1]-L.T_REF/2-(py-67)/S42; d=(X-W0[0],Y-W0[1]); return (d[0]*hu[0]+d[1]*hu[1]-L.HOTEL_IN,d[0]*hn[0]+d[1]*hn[1])
QA=lambda ax,ay:Q(ax/3+100,ay/3+560); QB=lambda bx,by:Q(bx/3+40,by/3); rad=math.radians
b=B(); b.col=(.5,.5,.5); LC=15.6; FT0=.8                    # height of the low ceiling, inner face of the street wall
def seg(p,q,z0,z1,mt,th=.5,wood=0,sk=""):                    # wall slab from p to q, both faces, in panels of about 6 ft
    l=math.dist(p,q)
    if l<.05 or z1-z0<.02: return
    u=((q[0]-p[0])/l,(q[1]-p[1])/l); n_=(-u[1]*th/2,u[0]*th/2); n=max(1,round(l/6)); f=lambda a,o:(p[0]+u[0]*a+n_[0]*o,p[1]+u[1]*a+n_[1]*o)
    for i in range(n):
        a,c=l*i/n,l*(i+1)/n; b.col=rh()
        for o in (1,-1):
            A_,C_=(f(a,o),f(c,o)) if o<0 else (f(c,o),f(a,o)); zw=z0
            if wood: zw=z0+wood; b.poly([(*A_,z0),(*C_,z0),(*C_,zw),(*A_,zw)],"HotelWood",None,((0,0),(1,0),(1,wood*FT),(0,wood*FT)))
            b.poly([(*A_,zw),(*C_,zw),(*C_,z1),(*A_,z1)],mt)
    for e_,o in ((0,1),(l,-1)): A_,C_=f(e_,o),f(e_,-o); b.poly([(*A_,z0),(*C_,z0),(*C_,z1),(*A_,z1)],mt)
    b.poly([(*f(0,-1),z1),(*f(l,-1),z1),(*f(l,1),z1),(*f(0,1),z1)],mt)
def run(P,z0,z1,mt,wood=0,th=.5): [seg(p,q,z0,z1,mt,th,wood) for p,q in zip(P,P[1:])]
def lerp2(p,q,t): return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
def leaves(p,q,h=8.2,mt="HotelDoor",z=0,open_=False):        # pair of doors standing proud of both faces of a wall
    l=math.dist(p,q); yaw=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); m_=lerp2(p,q,.5); w_=l/2
    put(b,*m_,z,yaw,[(-w_-.35,-.36,0,w_+.35,.36,h+.35,"DarkGranite"),(-w_,-.42,.03,-.03,.42,h,mt),(.03,-.42,.03,w_,.42,h,mt)]+[(x-.06,s_*.42-.05,3,x+.06,s_*.42+.05,4.6,"Brass","") for x in (-.4,.4) for s_ in (1,-1)])
def open_leaves(p,q,h=8.2,mt="HotelDoor"):                  # the same pair standing open, folded back into the foyer
    l=math.dist(p,q); yaw=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); m_=lerp2(p,q,.5); w_=l/2; f_=Q(420,383); s_=1 if (f_[0]-p[0])*-(q[1]-p[1])+(f_[1]-p[1])*(q[0]-p[0])>0 else -1; y_=lambda a,c:(min(s_*a,s_*c),max(s_*a,s_*c)); y0,y1=y_(.36,w_+.2); h0,h1=y_(w_-.75,w_-.63)
    put(b,*m_,0,yaw,[(-w_-.35,-.36,0,-w_,.36,h+.35,"DarkGranite"),(w_,-.36,0,w_+.35,.36,h+.35,"DarkGranite"),(-w_,-.36,h,w_,.36,h+.35,"DarkGranite","TBNS"),(-w_,y0,.05,-w_+.16,y1,h,mt),(w_-.16,y0,.05,w_,y1,h,mt),(-w_+.16,h0,3,-w_+.26,h1,4.6,"Brass"),(w_-.26,h0,3,w_-.16,h1,4.6,"Brass")])
# ---- the big room: lobby, corridor to 1 WTC, elevator hall, reception, down to the bar
VS0,VS1=59.1,97.4                                           # passage under the middle canopy
corr=[Q(349.3,70),Q(349.3,443)]; rot=[Q(342.7,432.3),Q(313,432.3),Q(288.3,433.3),Q(278,435.7),Q(261.7,441.7),Q(246.7,450),Q(238,456.7),Q(224,473.3),Q(214,490.7),Q(220,511.7),Q(213,508),Q(191.7,506.7),Q(191.7,520),Q(196.7,540),Q(206.7,560),Q(225,610)]
sF=rot[-1][0]; west=[(sF,FT0),(VS0,FT0),(VS1,FT0)]; so=[(105.5,FT0+7.6),(134,FT0+7.6),(134,FT0),(Q(347,1105)[0],FT0)]
barN=[Q(365,1138),Q(440,1117),Q(446,1070)]; bs=max(p[0] for p in barN)
desk_=[(157,barN[2][1]),(157,54),(133.3,54)]; lift_=[(133,38),(125,38),(125,71.6),(112,71.6),(112,38),(104,38)]
east=[(104,49),Q(408,781),Q(433,781),Q(433,738),Q(540,738),Q(540,707),Q(434,707),Q(398,711),Q(390,711),Q(389,680),Q(370,648),Q(375,625),Q(355,601),Q(388,574),Q(397,560),Q(397,70)]
LOB=corr+rot+west+so+barN+desk_+lift_+east
b.cap(LOB,.05,"HotelMarble")
# void to the plaza level: hole V of hotel.py, ceiling stepping up to its curved edge
V=HV; S0,S1=HVS; ns_=3; Dz=(20.5-LC)/ns_; cen=(HCS,HCT)
def offs(k):
    P=V[S0:S1+1]; o=[]
    for i,p in enumerate(P):
        u,v=P[max(0,i-1)],P[min(len(P)-1,i+1)]; l=math.dist(u,v); o.append((p[0]-(v[1]-u[1])/l*k*HVN,p[1]+(v[0]-u[0])/l*k*HVN))
    return [(x,max(y,FT0+.25)) for x,y in o]
H_=[V[:S0]+offs(1.7*k)+V[S1+1:] for k in range(ns_+1)]
holed(LOB,[H_[-1]],LC,"HotelCeiling",False)
for k in range(ns_):
    A_,C_=offs(1.7*k),offs(1.7*(k+1)); z=20.5-Dz*k
    for i in range(len(A_)-1):
        q=[(*A_[i],z),(*A_[i+1],z),(*C_[i+1],z),(*C_[i],z)]; n_=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0])); b.poly(q if n_.z<0 else q[::-1],"HotelWall")
        q=[(*C_[i],z-Dz),(*C_[i+1],z-Dz),(*C_[i+1],z),(*C_[i],z)]; b.poly(q,"HotelWall"); b.poly(q[::-1],"HotelWall")
for i in list(range(S0))+list(range(S1,len(V))): p,q=V[i],V[(i+1)%len(V)]; f_=[(*p,LC),(*q,LC),(*q,22),(*p,22)]; b.poly(f_,"HotelWall"); b.poly(f_[::-1],"HotelWall")
P=offs(.35); acc=0
for p,q in zip(P,P[1:]):                                    # stacks of lit discs along the curved edge
    l=math.dist(p,q); acc+=l
    if acc>6.4 and math.dist(p,cen)>13: acc=0; [b.lathe([(0,15.6+i*.95),(.55,15.65+i*.95),(.72,15.95+i*.95),(.55,16.2+i*.95),(0,16.25+i*.95)],14,"SconceGlow",p[0],p[1]) for i in range(6)]
# walls
run(corr,0,LC,"HotelWall",3.4); run(rot,0,LC,"HotelWall",3.4); seg(rot[-1],(sF,FT0),0,LC,"HotelWood")
GZ=11.6
def glassfront(s0,s1,t,z0,z1,n,bars=(8.,)):                 # white grid with clear glass
    for i in range(n): a,c=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n; b.poly([(a,t,z0),(c,t,z0),(c,t,z1),(a,t,z1)],"LobbyGlass")
    for i in range(n+1): a=s0+(s1-s0)*i/n; b.box(a-.16,t-.3,z0,a+.16,t+.3,z1,"FrameWhite","TB")
    for z in (z0,)+bars+(z1-.3,): b.box(s0,t-.25,z,s1,t+.25,z+.32,"FrameWhite","EW")
glassfront(sF-2,VS0,-5.,.05,21.7,9,(4.2,8.2,12.4,17.)); [seg((x_,FT0),(x_,-5.),0,21.7,"HotelWood") for x_ in (sF-2,VS0)]; b.poly([(sF-2,-5,21.6),(sF-2,.9,21.6),(VS0,.9,21.6),(VS0,-5,21.6)],"HotelCeiling"); seg((sF-2,FT0),(sF,FT0),0,LC,"HotelWood")
print("rotunda",[tuple(round(v,1) for v in p) for p in corr+rot],"east",[tuple(round(v,1) for v in p) for p in east]); glassfront(VS0,105.5,FT0-.3,12.4,21.7,9,(15.6,18.8))
run([(105.5,FT0),(105.5,FT0+7.6),(134,FT0+7.6),(134,FT0)],0,LC,"HotelWood"); seg((134,FT0),so[-1],0,LC,"HotelWall",.5,3.4)
D3=((64.6,"SM_SwingDoors"),(78.2,"SM_RevolvingDoor"),(91.8,"SM_SwingDoors")); xs_=[VS0]+[v for d,_ in D3 for v in (d-3.5,d+3.5)]+[VS1]
for k in range(0,len(xs_),2): b.poly([(xs_[k],FT0,.3),(xs_[k+1],FT0,.3),(xs_[k+1],FT0,GZ),(xs_[k],FT0,GZ)],"LobbyGlass"); b.box(xs_[k],FT0-.12,0,xs_[k+1],FT0+.12,.35,"BrushedSteel")
for d,m_ in D3: b.poly([(d-3.5,FT0,8.3),(d+3.5,FT0,8.3),(d+3.5,FT0,GZ),(d-3.5,FT0,GZ)],"LobbyGlass"); place(m_,*hw(d,FT0),0,HYAW)
for x in xs_: b.box(x-.14,FT0-.2,0,x+.14,FT0+.2,GZ,"BrushedSteel","TB")
b.box(VS0,FT0-.3,8.05,VS1,FT0+.3,8.4,"BrushedSteel","EW"); b.box(VS0,FT0-.35,GZ,VS1,FT0+.35,12.4,"FrameWhite"); b.box(VS1-.1,FT0-.3,0,105.5,FT0+.3,12.4,"HotelWood")
b.lathe([(4.4,8.5),(4.4,9.6),(0,9.7)],40,"BrushedSteel",78.2,FT0+1.2); b.lathe([(0,8.5),(4.4,8.5)],40,"DarkMetal",78.2,FT0+1.2)
for i in range(6): x=60.5+i*.0; 
for x in (61,68.5,73,83.5,88,95): place("SM_FlowersTub",*hw(x,FT0+.1),10.2,i*40,.55) if False else None
run(desk_,0,LC,"HotelWall",3.4); run([barN[2],desk_[0]],0,LC,"HotelWall",3.4); run([(104,38),(104,49)],0,LC,"HotelWall",3.4); run(east[:4],0,LC,"HotelWall",3.4); seg(east[3],east[4],0,LC,"HotelWall",.5,3.4); seg(east[4],east[5],0,LC,"HotelWood"); leaves(lerp2(east[4],east[5],.2),lerp2(east[4],east[5],.8))
run(east[5:9],0,LC,"HotelWall",3.4); run(east[8:15],0,LC,"HotelWood")
liftbank(0,LC,38.05)
for x0,x1 in ((104,112),(125,133)): seg((x0,38),(x1,38),0,LC,"HotelWood",.6)
# ---- corridor: red marble and light wood, doors to the ballroom, revolving door to 1 WTC
A0,A1=Q(397,70),Q(397,440); W_=lambda py:Q(397,py)
for ya,yc,mt in ((70,134,"HotelWall"),(134,153,"HotelWood"),(153,170,"RedMarble"),(189,344,"HotelWood"),(422,440,"RedMarble"),(440,560,"HotelWood")): seg(W_(ya),W_(yc),0,LC,mt)
seg(W_(170),W_(189),8.6,LC,"HotelWood"); leaves(W_(171.5),W_(187.5))
seg(W_(344),W_(422),9.2,LC,"RedMarble",.9)
for k in range(5): y=344+78*k/4; p=W_(y); put(b,*p,0,HYB,[(-.7,-.55,0,.7,.55,9.2,"RedMarble")]) if True else None
for k in range(4): y0,y1=345.5+19.5*k,362+19.5*k; (open_leaves if k in (1,2) else leaves)(W_(y0+1),W_(y1),8.6,"HotelWood")
rv=Q(374,153); place("SM_RevolvingDoor",*hw(*rv),0,0); gy=153
for x0,x1 in ((349.3,363.5),(384.5,397)):
    p,q=Q(x0,gy),Q(x1,gy); b.poly([(*p,.3),(*q,.3),(*q,8.3),(*p,8.3)],"LobbyGlass"); seg(p,q,0,.35,"BrushedSteel",.25)
p,q=Q(349.3,gy),Q(397,gy); seg(p,q,8,8.4,"BrushedSteel",.6); b.poly([(*p,8.4),(*q,8.4),(*q,LC),(*p,LC)],"LobbyGlass")
def strip(pa,pb,w0,w1,z,mt):                                 # band on the floor along a line, between two offsets
    l=math.dist(pa,pb); u=((pb[0]-pa[0])/l,(pb[1]-pa[1])/l); o=lambda p,d:(p[0]-u[1]*d,p[1]+u[0]*d,z); q=[o(pa,w0),o(pb,w0),o(pb,w1),o(pa,w1)]; n_=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0])); b.poly(q if n_.z>0 else q[::-1],mt)
c0,c1=Q(373.2,170),Q(373.2,440); strip(c0,c1,-5.2,5.2,.062,"LobbyMarble"); strip(lerp2(c0,c1,.012),lerp2(c0,c1,.988),-4.2,4.2,.07,"DarkGranite")
for k in range(5): p=lerp2(c0,c1,(k+.5)/5); a=math.atan2(c1[1]-c0[1],c1[0]-c0[0]); put(b,*p,LC-.5,math.degrees(a),[(-6,-3.6,.42,6,3.6,.5,"LightPanel","")]+[(-6.4,-4,0,6.4,-3.6,.5,"HotelWall","T"),(-6.4,3.6,0,6.4,4,.5,"HotelWall","T"),(-6.4,-3.6,0,-6,3.6,.5,"HotelWall","T"),(6,-3.6,0,6.4,3.6,.5,"HotelWall","T")]); LT.append(dict(k="hotel",p=(*hw(*p),11.5)))
sp=W_(383); wv=Q(390,383); fa=math.degrees(math.atan2(wv[1]-sp[1],wv[0]-sp[0])); q_=lerp2(sp,wv,.27); sign(b,"GRAND  BALLROOM",*q_,10.6,1.5,"Brass",fa)
for y in (205,250,300): p,q=Q(349.3,y),Q(349.3,y+16); leaves(p,q,8,"HotelWood")
# wall art, sconces
for k,ya in enumerate((215,262,310)):
    p=Q(396.0,ya); put(b,*p,4.6,fa,[(-.12,-2.4,0,.25,2.4,3.6,"Brass","")]); c_,s_=math.cos(math.radians(fa)),math.sin(math.radians(fa)); b.poly([(p[0]+.28*c_-v*s_,p[1]+.28*s_+v*c_,z) for v,z in ((-2.2,4.8),(2.2,4.8),(2.2,8.0),(-2.2,8.0))],f"G_Art{(k*2)%4+1}",None,((0,0),(1,0),(1,1),(0,1)))
# ---- floor: marble along the entrance, carpet beyond the S-shaped edge
edge=HV[HVS[0]+9:HVS[1]+1]
carp=[Q(349,441),Q(262,448),Q(226,476),Q(217,515),Q(200,520),Q(224,600),Q(268,592),Q(281.7,618)]+edge+[(99,FT0+1),(105,FT0+8.4),(134.5,FT0+8.4),(134.5,FT0+1),(so[-1][0]-1,FT0+1),barN[0],barN[1],barN[2],(156,barN[2][1]),(156,21),(134,21),(133.5,36.8),(103,36.8),Q(405,781),Q(398,730),Q(388,711),Q(386,682),Q(366,650),Q(352,602),Q(386,572),Q(395,558),Q(395,441)]
b.cap(carp,.085,"HotelCarpet")
for p,q in zip(edge,edge[1:]): strip(p,q,-.55,.55,.1,"DarkGranite")
# ---- columns: white, with a black base and brass rings, on the drawn places
def pillar(x,y,z0,z1,r=1.5): b.lathe([(r+.14,z0),(r+.14,z0+.8),(r,z0+.85)],28,"DarkGranite",x,y); b.lathe([(r,z0+.85),(r,z1)],28,"HotelWall",x,y); [b.lathe([(r+.03,z),(r+.05,z+.06),(r+.03,z+.12)],28,"Brass",x,y) for z in (z0+5.2,z0+9.6) if z<z1]
for px,py,top in ((258,521,LC),(343,521,LC),(283,597,22),(306,670,22),(334,754,22),(355,840,22),(382,903,LC),(394,741,LC)): pillar(*Q(px,py),0,top)
for ax,ay in ((877,1310),(780,1317),(690,1347),(609,1403),(548,1477)): p=QB(ax,ay); b.lathe([(.62,.05),(.62,.6),(.45,.65),(.45,LC-1),(.7,LC-.6),(.7,LC)],18,"RedMarble",*p); b.lathe([(.72,LC-1.3),(.8,LC-1.0),(.72,LC-.7)],18,"SconceGlow",*p)
# lamps: hanging alabaster bowls in lit squares
def bowl(x,y,z=LC,r=2.6,mt="SconceGlow"):
    b.lathe([(0,z-3.2),(r*.45,z-3.05),(r*.8,z-2.6),(r,z-2.0)],28,mt,x,y); b.lathe([(r,z-2.0),(r+.12,z-1.9),(r,z-1.8)],28,"Brass",x,y); [bar3(b,(x+r*math.cos(rad(a)),y+r*math.sin(rad(a)),z-1.9),(x+.3*math.cos(rad(a)),y+.3*math.sin(rad(a)),z),.06,"Brass") for a in range(0,360,60)]
BOWL=[Q(300,480),Q(372,520),Q(330,590),Q(372,770),Q(368,880),(142,34),(118.5,20)]
for p in BOWL: bowl(*p); LT.append(dict(k="hotel",p=(*hw(*p),10.5)))
for x in range(-60,186,8):
    for y in range(4,90,8):
        ins=lambda P_:sum((P_[i][1]>y)!=(P_[i-1][1]>y) and x<(P_[i-1][0]-P_[i][0])*(y-P_[i][1])/(P_[i-1][1]-P_[i][1])+P_[i][0] for i in range(len(P_)))%2
        if ins(LOB) and not ins(H_[-1]) and min(math.dist((x,y),p) for p in BOWL)>3.6: b.lathe([(0,LC-.03),(.36,LC-.03)],10,"HotelDownlight",x,y)
# ---- fountain under the stair: black basin on red marble, red marble wall with a carved stone
cpt=lambda r,a:(HCS+r*math.cos(rad(a)),HCT+r*math.sin(rad(a)))
def ringseg(r0,r1,z0,z1,a0,a1,mt,n=20,top=None):
    for i in range(n):
        u,v=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; A_,C_,D_,E_=cpt(r1,u),cpt(r1,v),cpt(r0,v),cpt(r0,u)
        b.poly([(*A_,z0),(*C_,z0),(*C_,z1),(*A_,z1)],mt); b.poly([(*D_,z0),(*E_,z0),(*E_,z1),(*D_,z1)],mt); b.poly([(*E_,z1),(*A_,z1),(*C_,z1),(*D_,z1)],top or mt)
    for a,sg in ((a0,1),(a1,-1)): q=[(*cpt(r0,a),z0),(*cpt(r1,a),z0),(*cpt(r1,a),z1),(*cpt(r0,a),z1)]; b.poly(q if sg>0 else q[::-1],mt)
F0_,F1_=205,300                                             # room-frame angles: the west side, under the landing
ringseg(3.2,9.4,.05,1.5,F0_,F1_,"RedMarble"); ringseg(3.6,9.0,1.5,1.52,F0_+4,F1_-4,"Water"); ringseg(3.0,3.8,1.5,2.0,F0_,F1_,"DarkGranite"); ringseg(8.8,9.6,1.5,2.0,F0_,F1_,"DarkGranite")
for a0,a1 in ((F0_,F0_+5),(F1_-5,F1_)): ringseg(3.8,8.8,1.5,2.0,a0,a1,"DarkGranite",2)
for a in range(F0_+14,F1_-10,13):
    for r in (5,7.4): x,y=cpt(r,a); b.lathe([(.05,1.5),(.16,2.0),(.09,2.7),(.02,3.15),(0,3.2)],8,"ShopGlass",x,y)
ringseg(9.75,10.15,.05,7.4,F0_-2,F1_+2,"RedMarble",24); x,y=cpt(9.7,252); put(b,x,y,3.6,252+180,[(0,-1.1,0,.7,1.1,2.6,"PlazaStone",""),(.7,-.7,.5,.85,.2,2.0,"PlazaStone",""),(.7,.1,.3,.95,.8,1.3,"PlazaStone","")])
# ---- concierge and bell desk in the curved wood wall, luggage carts
p=Q(366,612); put(b,*p,0,HYB+20,[(-1.2,-5,0,1.2,5,3.5,"HotelWood"),(-1.4,-5.2,3.5,1.4,5.2,3.7,"DarkGranite","")]); p=Q(360,634); b.lathe([(1.5,.05),(1.7,2.4),(1.6,2.5),(0,2.5)],24,"DarkGranite",*p); TREES=[(*Q(380,596),0,.4),(*Q(396,700),0,.4)]
def cart(x,y,yaw): put(b,x,y,0,yaw,[(-2,-1.1,.55,2,1.1,.75,"FabricRose","")]+[(sx*1.9-.07,sy*1-.07,.1,sx*1.9+.07,sy*1+.07,5.2,"Brass","B") for sx in (-1,1) for sy in (-1,1)]+[(-1.97,-.07+sy,5.2,1.97,.07+sy,5.34,"Brass","") for sy in (-1,1)]+[(sx*1.9-.07,-1,5.6,sx*1.9+.07,1,5.74,"Brass","") for sx in (-1,1)]+[(-1.5,-.8,.75,.2,.7,2.7,"DarkMetal",""),(.3,-.7,.75,1.5,.6,2.2,"FabricTeal","")])
cart(*Q(345,752),70); cart(*Q(322,870),20)
# ---- reception: L-shaped desk, wood back wall with glowing panels, lilies
for q in ((149.4,24,152.4,52),(134.5,49,149.4,52)): b.box(q[0],q[1],0,q[2],q[3],3.5,"HotelWood","B"); b.box(q[0]-.3,q[1]-.3,3.5,q[2]+.3,q[3]+.3,3.72,"DarkGranite","")
b.box(156.3,24,0,156.8,53,LC,"HotelWood","B")
for i in range(5):                                          # framed pictures (WTC Helper's own drawings)
    t0,t1=25.5+i*5.4,29.2+i*5.4; b.box(156.1,t0-.15,5.0,156.3,t1+.15,9.4,"Brass","E"); b.poly([(156.07,t1,5.15),(156.07,t0,5.15),(156.07,t0,9.25),(156.07,t1,9.25)],f"G_Art{i%4+1}",None,((0,0),(1,0),(1,1),(0,1)))
for y in (28,35,42,48): hq("computer_term",151.6,y,3.72,180,True) or put(b,151.6,y,3.72,180,[(-.5,-.6,0,.4,.6,1.0,"Putty",""),(.4,-.5,.12,.42,.5,.9,"HotelGlowPanel","")]); b.lathe([(.35,3.72),(.1,3.8),(.08,4.9)],12,"Brass",149.9,y+2.2); b.lathe([(.55,4.9),(.38,5.6)],16,"SconceGlow",149.9,y+2.2)
b.lathe([(.4,3.72),(.28,4.6),(.42,5.0),(0,4.9)],14,"FrameWhite",150.6,25.2); sign(b,"FRONT DESK",156.0,38,11.6,.9,"Brass",180); LT.append(dict(k="hotel",p=(*hw(146,40),10)))
# ---- seating
def group(x,y,yaw,f1="FabricTeal",f2="FabricRose"):
    c,s=math.cos(rad(yaw)),math.sin(rad(yaw)); t=lambda u,v:(x+u*c-v*s,y+u*s+v*c); sofa(*t(0,4),0,6.4,yaw,f1); sofa(*t(-5.2,0),0,3,yaw+90,f2); sofa(*t(5.2,0),0,3,yaw-90,f2); lowtable(*t(0,0),0)
    for u in (-4.6,4.6): X_,Y_=t(u,4.6); b.lathe([(.8,0),(.8,2.1),(0,2.12)],16,"HotelDoor",X_,Y_); b.lathe([(.3,2.12),(.12,2.3),(.3,2.9),(.1,3.3)],12,"Brass",X_,Y_); b.lathe([(.75,3.2),(.4,4.3)],16,"SconceGlow",X_,Y_)
SEATG=[(*Q(268,488),10),(*Q(318,470),60),(*Q(300,545),200),(*Q(350,565),20),(144,12.5,180),(168,13,180),(168,30,0)]
for i,g_ in enumerate(SEATG): group(*g_,*(("FabricTeal","FabricRose") if i%2 else ("FabricRose","FabricTeal")))
TREES+=[(*Q(232,490),0,.42),(*Q(338,447),0,.4),(*Q(356,447),0,.4),(*Q(390,447),0,.4),(99.6,35.5,0,.42),(136.5,35.5,0,.4),(133,4,0,.42),(178,4,0,.4),(155,19,0,.42),(sF+3,FT0+2.2,0,.42),(VS0-2.6,FT0+2.4,0,.4),(103,FT0+3,0,.4)]
# ---- ballroom 109 x 80 ft, foyer in front of it
BX=lambda px,py:Q(px,py); BH=18.; bal=[Q(407,441),Q(407,691),Q(748,691),Q(748,441)]; foy=[Q(400.5,283),Q(400.5,440),Q(585,440),Q(585,283)]
b.cap(bal,.05,"HotelCarpet"); b.cap(foy,.05,"HotelCarpet"); b.cap(foy,LC,"HotelCeiling",False)
hy=math.degrees(math.atan2(bal[3][1]-bal[0][1],bal[3][0]-bal[0][0])); bc=lerp2(bal[0],bal[2],.5); bw,bd_=math.dist(bal[0],bal[3])/2,math.dist(bal[0],bal[1])/2
BL_=lambda u,v:(bc[0]+u*math.cos(rad(hy))-v*math.sin(rad(hy)),bc[1]+u*math.sin(rad(hy))+v*math.cos(rad(hy)))
cov=[(cu,cv) for cu in (-34,0,34) for cv in (-19,19)]; holed(bal,[[BL_(cu+a*12,cv+d*8) for a,d in ((-1,-1),(1,-1),(1,1),(-1,1))] for cu,cv in cov],BH,"HotelCeiling",False)
for cu,cv in cov:                                           # brass coves with hanging rods, as in the photo of the old ballroom
    R_=[BL_(cu+a*12,cv+d*8) for a,d in ((-1,-1),(1,-1),(1,1),(-1,1))]; T_=[BL_(cu+a*8,cv+d*5) for a,d in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): j=(i+1)%4; q=[(*R_[i],BH),(*R_[j],BH),(*T_[j],BH+2.6),(*T_[i],BH+2.6)]; n_=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[0])); b.poly(q if n_.z<0 else q[::-1],"Brass")
    b.cap(T_,BH+2.6,"LightPanel",False); c_=BL_(cu,cv)
    for a in range(0,360,20): u,v=math.cos(rad(a)),math.sin(rad(a)); bar3(b,(*c_,BH+.4),(*BL_(cu+u*9,cv+v*6),BH+1.3),.1,"Brass")
    b.lathe([(0,BH-1.2),(.8,BH-1),(1.0,BH-.2),(.6,BH+.8),(0,BH+1)],16,"SconceGlow",*c_); LT.append(dict(k="hotel",p=(*hw(*c_),14.5)))
for i in range(4): p,q=bal[i],bal[(i+1)%4]; seg(p,q,0,BH,"HotelWood",.5) if i!=3 else None
for k in range(11):                                          # movable wall panels and wall lamps
    for v in (-bd_+.4,bd_-.4): x,y=BL_(-bw+7+k*(2*bw-14)/10,v); b.lathe([(.35,7.0),(.5,7.6),(.2,8.4)],12,"SconceGlow",x,y)
yB=[(407,421),(442,474.5),(492,528),(546,580)]              # north wall with its doors to the foyer; east part closed
D_N=[(421,441),(474.5,491),(528,546),(600,616),(655,672)]; xa=407
for x0,x1 in D_N:
    seg(Q(xa,441),Q(x0,441),0,BH,"HotelWood",.9); seg(Q(x0,441),Q(x1,441),8.8,BH,"HotelWood",.9)
    if x1<586: place("SM_SwingDoors",*hw(*Q((x0+x1)/2,441)),0,0)
    else: leaves(Q(x0+1,441),Q(x1-1,441),8.6)
    xa=x1
seg(Q(xa,441),Q(748,441),0,BH,"HotelWood",.9)
run([Q(407,690),Q(407,441)],0,BH,"HotelWood"); run([Q(400.5,283),Q(585,283),Q(585,440)],0,LC,"HotelWall",3.4)
for px in (499,): [b.box(p[0]-1.2,p[1]-1.2,0,p[0]+1.2,p[1]+1.2,LC,"HotelWood","TB") for p in (Q(px,335),)]
for x0,x1 in ((430,523),(549,580)): p,q=Q(x0,393),Q(x1,393); m_=lerp2(p,q,.5); put(b,*m_,0,hy,[(-math.dist(p,q)/2,-1.5,0,math.dist(p,q)/2,1.5,2.5,"Linen","B")]+[(-3+i*2,-.6,2.5,-2+i*2,.5,2.8,"BrushedSteel","") for i in range(4)])
for x,y in ((450,330),(540,330)): bowl(*Q(x,y)); LT.append(dict(k="hotel",p=(*hw(*Q(x,y)),10.5)))
put(b,*BL_(bw-7,0),0,hy,[(-6,-18,0,6,18,2,"HotelDoor","B"),(-6,-18,2,6,18,2.05,"HotelCarpet","B")]); put(b,*BL_(bw-8,-7),2.05,hy,[(-.8,-1,0,.6,1,4,"HotelDoor","B")]); put(b,*BL_(bw-1.4,0),3.5,hy,[(-.2,-9,0,.2,9,11,"HotelDoor",""),(-.25,-8.6,.4,-.2,8.6,10.6,"FabricTeal","")])
BT=[BL_(-bw+12+12.4*i,-bd_+11+14.4*j) for i in range(7) for j in range(5) if not (i==6 and 0<j<4)]; HSEAT=[]
_S=SIT; SIT=[]
for i,p in enumerate(BT): table2(b,*p,.05,2.6,8,"FabricRose",22,[i%8] if False else None)
SIT=_S
# ---- Tall Ships Bar & Grill at the Liberty Street end: dark wood, long bar, brass lamps, sails
tb=[Q(365,1140),Q(440,1119),Q(470,1104),Q(640,1104),Q(640,1212),Q(618,1225),Q(386,1225)]; b.cap(tb,.05,"HotelWood"); b.cap(tb,12.4,"HotelDoor",False)
run([tb[1],tb[2],tb[3],tb[4],tb[5]],0,LC,"HotelDoor"); run([tb[6],tb[0]],0,LC,"HotelDoor")
pk=[barN[1],barN[2],Q(640,1070),Q(640,1104),Q(470,1104),tb[1]]; b.cap(pk,LC,"HotelCeiling",False); b.cap([barN[0],barN[1],tb[1],tb[0],so[-1]],LC,"HotelCeiling",False); LT.extend(dict(k="hotel",p=(*hw(*q),11.5)) for q in ((181,11),(198,45))); seg(so[-1],tb[0],0,LC,"HotelWall",.5,3.4); seg((so[-1][0]-.21,so[-1][1]-.4),(tb[0][0]-.21,tb[0][1]-.4),0,LC,"DarkGranite",.2); seg(pk[2],pk[3],0,LC,"HotelWall",.5,3.4)   # pocket beside the bar: ceiling and end wall (ESTIMATE)
p,q=tb[0],tb[1]; seg(p,lerp2(p,q,.3),0,LC,"HotelDoor"); seg(lerp2(p,q,.3),lerp2(p,q,.7),8.2,LC,"HotelDoor",.6); seg(lerp2(p,q,.7),q,0,LC,"HotelDoor"); m_=lerp2(p,q,.5); ya=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])); place("SM_SwingDoors",*hw(*m_),0,ya+HYAW)
o_=(-(q[1]-p[1])/math.dist(p,q),(q[0]-p[0])/math.dist(p,q)); o_=o_ if o_[0]<0 else (-o_[0],-o_[1]); sign(b,"TALL SHIPS BAR & GRILL",m_[0]+o_[0]*.4,m_[1]+o_[1]*.4,9.3,.85,"Brass",math.degrees(math.atan2(o_[1],o_[0])))
T0=Q(500,1165); ty=math.degrees(math.atan2(Q(600,1165)[1]-T0[1],Q(600,1165)[0]-T0[0])); TT=lambda px,py:Q(px,py)
put(b,*Q(550,1128),0,ty,[(-22,-1.1,0,22,1.1,3.4,"HotelDoor","B"),(-22.4,-1.5,3.4,22.4,1.4,3.62,"PianoBlack",""),(-22,-1.75,.5,22,-1.65,.62,"Brass","")])
put(b,*Q(550,1110),0,ty,[(-22,-.9,0,22,.9,3.2,"HotelDoor","B"),(-22,.4,3.2,22,.8,9,"HotelDoor",""),(-20,.3,4,20,.42,8.4,"HotelGlowPanel","")]+[(-20,-.4,z,20,.4,z+.08,"ShopGlass","") for z in (4.6,5.9,7.2)])
RB=random.Random(12); u_=(math.cos(rad(ty)),math.sin(rad(ty))); bp=Q(550,1110)
for z in (3.2,4.68,5.98,7.28):
    for i in range(62): d=-19.6+i*.64+RB.uniform(-.1,.1); r=RB.uniform(.1,.15); b.lathe([(r,z),(r,z+.62),(.045,z+.8),(.045,z+1.0),(0,z+1.0)],6,RB.choice(["ShopGlass","Brass","HotelDoor","ChairGreen","RedMarble","SkyGlass"]),bp[0]+u_[0]*d,bp[1]+u_[1]*d)
STO=[]
for i in range(14): p=Q(487+i*9.6,1139.5); STO.append(p); hq("bar_stool",*p,.05,ty-90) or b.lathe([(.7,.05),(.1,.2),(.1,2.4),(.62,2.45),(.62,2.65),(0,2.68)],14,"HotelDoor",*p)
for i in range(7): p=Q(490+i*20,1128); b.lathe([(.05,9.6),(.05,12.4)],5,"Brass",*p); b.lathe([(.6,9.0),(.35,9.6),(.05,9.8)],14,"Brass",*p); b.lathe([(0,8.8),(.38,8.95),(.3,9.2)],12,"SconceGlow",*p)
for i in range(6):
    for py in (1170,1200): p=Q(415+i*38,py); table2(b,*p,.05,1.5,4,"Leather",45)
_ms=[Q(455+i*62,1185) for i in range(3)]
for x,y in _ms:                                             # model ships' sails under the ceiling
    for k in range(3): p=(x-2.5+k*2.4,y); q=[(p[0],p[1],8.7),(p[0]+2.0,p[1]+.5,8.7),(p[0]+1.6,p[1]+.2,11.6),(p[0]+.3,p[1],11.6)]; b.poly(q,"Linen"); b.poly(q[::-1],"Linen")
    LT.append(dict(k="hotel",p=(*hw(x,y),7.5)))
LT.append(dict(k="hotel",p=(*hw(*Q(550,1145)),8.5)))
sign(b,"Marriott",71.7,-29.5,12.84,1.75,"HotelSign",-90); sign(b,"WORLD TRADE CENTER HOTEL",84.2,-29.5,13.02,1.0,"HotelSign",-90); k_=[(67.3+.62*math.cos(rad(a)),-29.5,13.45+.62*math.sin(rad(a))) for a in range(0,360,20)]; b.poly(k_,"HotelSign")
hqout("@hotel2"); b.out("SM_HotelGround",True); place("SM_HotelGround",*hw(0,0),0,HYAW)
for i,(x,y,z,k) in enumerate(TREES): place("SM_PlanterSmall",*hw(x,y),z,0,.8); place(f"SM_Tree{i%3}",*hw(x,y),z+1.3,i*50,k*.62)
for s_,t_ in ((40,34),(76,12),(118.5,50)): LT.append(dict(k="hotel",p=(*hw(s_,t_),12)))
json.dump(dict(seats=[[round(v,2) for v in (*p,0)] for p in STO],tables=[[round(v,2) for v in p] for p in BT],groups=[[round(v,2) for v in g] for g in SEATG],yaw=ty,ball=hy),open(os.path.join(R,"export","hotel.json"),"w"))

b=B(); sign(b,"Marriott",(GAP[0]+GAP[1])/2,-IN+.33,GAP[2]+2.7,2.3,"Brass",90); sign(b,"WORLD TRADE CENTER",(GAP[0]+GAP[1])/2,-IN+.33,GAP[2]+1.5,.95,"Brass",90); b.out("SM_HotelLinkSign",collide=False); place("SM_HotelLinkSign",*L.T1)
