# Elevators one can ride (v0.9). Cab frame: origin on the floor in the middle of the doorway, +x out to the landing. Runs inside build_exterior.py before the lobbies.
# ESTIMATES: cab size, doors, finishes and panel. The lift banks themselves are where the drawings put them (NCSTAR 1-7 Fig 2-4, sheets A-A-153 and A-A-166).
DW2,DH,CABW,CABD,CABH=2.3,7.6,3.55,6.9,8.3; CABS=[]            # half door width, door height, half cab width, depth, height (ft)
STOPS={1:[("L","Lobby"),("96","Private offices"),("100","Open-plan offices"),("106","Banquet rooms"),("107","Windows on the World")],2:[("L","Lobby"),("97","Trading floor"),("107","Top of the World"),("R","Rooftop deck")]}
def quadwall(b,ax,c,u0,u1,z0,z1,mt,sg):                        # upright rectangle on the line x=c or y=c, facing sg
    if u1-u0<1e-4 or z1-z0<1e-4: return
    p,q=((u1,c),(u0,c)) if ax=="x" else ((c,u0),(c,u1))
    if sg<0: p,q=q,p
    b.poly([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mt)
def cabwall(b,ax,c,lo,hi,z0,z1,mt,sg,cs):                     # wall with an opening at each lift
    e=lo
    for v in sorted(cs): quadwall(b,ax,c,e,v-DW2,z0,z1,mt,sg); quadwall(b,ax,c,v-DW2,v+DW2,z0+DH,z1,mt,sg); e=v+DW2
    quadwall(b,ax,c,e,hi,z0,z1,mt,sg)
def cab(tw,stop,x,y,z,yaw):                                    # tower frame, z in feet above the Concourse
    p=L.up(tw,x,y); a=yaw+90*(tw-1); place("SM_LiftCab",*p,z,a); CABS.append(dict(t=tw,s=stop,p=[round(p[0]*FT,4),round(p[1]*FT,4),round(z*FT,4)],yaw=a%360))
b=B(); w_,d_,h_=CABW,CABD,CABH; J_=.55
def tube_(b,p,q,r,mt,n=10):                                    # round bar with closed ends
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); R=[u*math.cos(2*math.pi*k/n)*r+v*math.sin(2*math.pi*k/n)*r for k in range(n)]
    for k in range(n): a_,e_=R[k],R[(k+1)%n]; b.poly([tuple(p+a_),tuple(p+e_),tuple(q+e_),tuple(q+a_)],mt)
    b.poly([tuple(q+c) for c in R],mt); b.poly([tuple(p+c) for c in R[::-1]],mt)
# closed shell behind everything, facing inwards: whatever joint is left open shows dark metal, never the sky (v1.1)
e_=.12; X0,X1,Y1,Z1=-d_-e_,-J_-.004,w_+e_,h_+e_
quadwall(b,"y",X0,-Y1,Y1,-.1,Z1,"DarkMetal",1); [quadwall(b,"x",s*Y1,X0,X1,-.1,Z1,"DarkMetal",-s) for s in (-1,1)]; b.poly([(X0,Y1,Z1),(.0,Y1,Z1),(.0,-Y1,Z1),(X0,-Y1,Z1)],"DarkMetal"); b.poly([(X0,-Y1,-.03),(0.,-Y1,-.03),(0.,Y1,-.03),(X0,Y1,-.03)],"DarkMetal")
for s in (-1,1): quadwall(b,"y",-J_-.002,*sorted((s*DW2,s*Y1)),-.1,Z1,"DarkMetal",-1); quadwall(b,"y",-.02,*sorted((s*(DW2+.01),s*(DW2+2.6))),-.1,DH+.4,"DarkMetal",-1)
quadwall(b,"y",-J_-.002,-DW2,DW2,DH,Z1,"DarkMetal",-1)
for s in (-1,1):                                               # jambs through the wall, trim on the landing side
    quadwall(b,"x",s*DW2,-J_,.06,-.03,DH,"CabSteel",-s); b.box(.0,s*DW2,0,.08,s*(DW2+.32),DH+.32,"CabSteel","BW"); b.box(.08,s*(DW2+.26),0,.13,s*(DW2+.32),DH+.32,"Chrome","BW")
    b.box(-J_-.02,s*DW2,0,-J_,s*w_,h_,"CabSteel","EB")
    n_=3; P0_,P1_=-d_+.05,-J_-.04                                # three lining panels with shadow gaps, steel dado, rail and kick plate
    quadwall(b,"x",s*w_,-d_,-J_,0,h_,"DarkMetal",-s)
    for k in range(n_):
        xa,xb=P0_+(P1_-P0_)*k/n_+.03,P0_+(P1_-P0_)*(k+1)/n_-.03; b.col=rc(); b.box(xa,s*(w_-.09),3.32,xb,s*w_,h_-.42,"LiftPanel",""); b.box(xa+.05,s*(w_-.105),3.37,xb-.05,s*(w_-.09),h_-.47,"LiftPanel",""); b.box(xa,s*(w_-.09),.48,xb,s*w_,2.86,"CabSteel","")
    b.box(-d_,s*(w_-.06),2.9,-J_,s*w_,3.28,"CabSteel",""); b.box(-d_,s*(w_-.07),.02,-J_,s*w_,.42,"DarkMetal","")
    tube_(b,(-d_+.3,s*(w_-.27),3.09),(-J_-.4,s*(w_-.27),3.09),.062,"Chrome"); [tube_(b,(x,s*(w_-.27),3.09),(x,s*(w_-.05),3.09),.035,"Chrome",8) for x in (-6,-3.7,-1.4)]
b.box(.0,-DW2-.32,DH,.08,DW2+.32,DH+.32,"CabSteel","W"); b.box(.08,-DW2-.32,DH+.26,.13,DW2+.32,DH+.32,"Chrome","W"); b.poly([(-J_,-DW2,DH),(-J_,DW2,DH),(.06,DW2,DH),(.06,-DW2,DH)][::-1],"CabSteel"); b.box(-J_-.02,-DW2,DH,-J_,DW2,h_,"CabSteel","E")
quadwall(b,"y",-d_,-w_,w_,0,h_,"DarkMetal",1)
for k in range(3):                                             # back wall
    ya,yb=-w_+.12+(2*w_-.24)*k/3+.03,-w_+.12+(2*w_-.24)*(k+1)/3-.03; b.col=rc(); b.box(-d_,ya,3.32,-d_+.09,yb,h_-.42,"LiftPanel",""); b.box(-d_+.09,ya+.05,3.37,-d_+.105,yb-.05,h_-.47,"LiftPanel",""); b.box(-d_,ya,.48,-d_+.09,yb,2.86,"CabSteel","")
b.box(-d_,-w_,2.9,-d_+.06,w_,3.28,"CabSteel",""); b.box(-d_,-w_,.02,-d_+.07,w_,.42,"DarkMetal",""); tube_(b,(-d_+.27,-w_+.45,3.09),(-d_+.27,w_-.45,3.09),.062,"Chrome"); [tube_(b,(-d_+.27,y,3.09),(-d_+.05,y,3.09),.035,"Chrome",8) for y in (-2.4,0,2.4)]
b.poly([(-d_,-w_,.02),(-J_,-w_,.02),(-J_,w_,.02),(-d_,w_,.02)],"MatGrey"); b.poly([(-J_,-DW2,.02),(.08,-DW2,.02),(.08,DW2,.02),(-J_,DW2,.02)],"CabSteel"); [b.box(-J_+x,-DW2,.02,-J_+x+.05,DW2,.026,"Joint","B") for x in (.12,.2,.28)]
# ceiling: dark well with a hung steel tray, six downlights and a glowing slot all round
b.poly([(-d_,w_,h_),(-J_,w_,h_),(-J_,-w_,h_),(-d_,-w_,h_)],"FrameWhite"); tx0,tx1,ty=-d_+.42,-J_-.42,w_-.42; b.box(tx0,-ty,h_-.32,tx1,ty,h_-.2,"CabSteel","")
for y0,y1,x0,x1 in ((-ty-.24,-ty-.12,tx0,tx1),(ty+.12,ty+.24,tx0,tx1),(-ty,ty,tx0-.24,tx0-.12),(-ty,ty,tx1+.12,tx1+.24)): b.box(x0,y0,h_-.1,x1,y1,h_-.05,"LiftLight","T")
for x in (tx0+.75,(tx0+tx1)/2,tx1-.75):
    for y in (-ty*.55,ty*.55): b.lathe([(.27,h_-.325),(.27,h_-.35),(.21,h_-.35),(.19,h_-.335)][::-1],20,"Chrome",x,y); b.lathe([(0,h_-.34),(.2,h_-.34)],20,"LiftLight",x,y)
b.box(tx0+.05,-.02,h_-.325,tx1-.05,.02,h_-.315,"Joint","T")
b.box(-J_-.05,-3.3,2.6,-J_-.02,-2.42,6.35,"DarkMetal","E"); b.box(-J_-.062,-3.34,2.56,-J_-.02,-3.3,6.39,"Chrome","E"); b.box(-J_-.062,-2.42,2.56,-J_-.02,-2.38,6.39,"Chrome","E"); b.box(-J_-.06,-.85,DH+.12,-J_-.02,.85,DH+.58,"PianoBlack","E")      # button plate to the right of the door as you face it, floor display above
b.box(-J_-.06,2.5,4.7,-J_-.03,3.25,5.6,"Chrome","E"); b.box(-J_-.065,2.55,4.75,-J_-.06,3.2,5.55,"FrameWhite","E")          # framed certificate, blank
b.box(0,-3.05,3.3,.05,-2.75,4.1,"Chrome","W"); b.box(.05,-2.96,3.72,.07,-2.84,3.84,"LiftLight","W")                       # call plate on the landing
b.out("SM_LiftCab")
b=B(); b.box(-.07,-.004,-.02,.07,DW2+.14,DH+.12,"CabSteel",""); b.box(-.075,-.004,-.02,.075,.03,DH+.12,"DarkMetal",""); [b.box(sx*.07,.22,.45,sx*.082,DW2-.2,DH-.35,"CabSteel","") for sx in (-1,1)]; [b.box(sx*.07,.1,.06,sx*.08,DW2-.05,.36,"DarkMetal","") for sx in (-1,1)]; b.out("SM_LiftLeaf")
place("SM_LiftLeaf",0,0,-60)                                   # one copy out of sight, so both versions load it
