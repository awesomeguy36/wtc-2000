# Plaza sphere, modelled by eye from photos of the 1970s-2001 state (S9, S24, S25). Sizes: 25 ft high, 17 ft across (published); every cut line is an ESTIMATE read off the photos.
# The sculpture is a copyrighted artwork: this likeness is for study; the artwork belongs to its rights holders. Local frame: front is -y; lon 0 = front, + to the viewer's right.
from mathutils.geometry import delaunay_2d_cdt
SR,SZ,G_,D_=8.5,17.1,"SphereBronze","SpherePatina"
def sdir(lon,lat): a,b_=math.radians(lon),math.radians(lat); return Vector((math.sin(a)*math.cos(b_),-math.cos(a)*math.cos(b_),math.sin(b_)))
def spl(p,k=8,closed=False):                                # smooth line through the points
    o=[]; n=len(p)
    for i in range(n if closed else n-1):
        a,b_,c,d=(p[(i-1)%n],p[i],p[(i+1)%n],p[(i+2)%n]) if closed else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,n-1)])
        for j in range(k): t=j/k; o.append(tuple(.5*(2*b_[m]+(c[m]-a[m])*t+(2*a[m]-5*b_[m]+4*c[m]-d[m])*t*t+(3*b_[m]-a[m]-3*c[m]+d[m])*t**3) for m in (0,1)))
    return o+([] if closed else [tuple(p[-1])])
flat_=lambda q:((90-q[1])*math.sin(math.radians(q[0])),-(90-q[1])*math.cos(math.radians(q[0])))
def ribbon(p,w):
    q=[flat_(x) for x in spl(p,10)]; l,r=[],[]
    for i,c in enumerate(q):
        a,b_=q[max(0,i-1)],q[min(len(q)-1,i+1)]; k=math.dist(a,b_) or 1; nx,ny=-(b_[1]-a[1])/k*w,(b_[0]-a[0])/k*w; l.append((c[0]+nx,c[1]+ny)); r.append((c[0]-nx,c[1]-ny))
    return l+r[::-1]
openA=[flat_(q) for q in spl([(19,-1),(20.5,-8),(21.7,-18.6),(20.5,-32),(17,-46),(10,-60)],6)+spl([(30,-66),(75,-66),(115,-62),(148,-50),(166,-30),(174,-8),(168,12),(150,26),(128,34),(95,33),(68,25),(48,20),(32,18),(23,12),(19.5,4)],6)]
openB=[flat_(q) for q in spl([(-39,-11),(-47,-2),(-58,5),(-72,7),(-86,2),(-97,-9),(-100,-20)],6)+spl([(-94,-28),(-80,-27),(-68,-21)],6)+spl([(-66,-20.4),(-54,-15.5),(-41,-11.6)],5)]
openC=[flat_(q) for q in spl([(-68,-21),(-60,-26),(-53,-31),(-40,-39),(-27,-46.6),(-21,-60),(-20,-69)],6)+spl([(-70,-70),(-112,-64),(-128,-48),(-122,-34),(-104,-24),(-94,-22)],6)]
HOLES=[openA,openB,openC,ribbon([(-41,-11.4),(-25,-6),(-9,-3),(5,-1.6),(20,-1.3)],1.15),ribbon([(172,-4),(192,-8),(210,-16),(230,-30),(244,-44)],1.5),ribbon([(-66,4),(-63,18),(-58,39),(-54,62),(-54,82)],1.0),ribbon([(-54,82),(46,80),(46,64),(60,40),(70,24)],1.0)]
def pip(p,poly):
    c=False
    for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
        if (y0>p[1])!=(y1>p[1]) and p[0]<(x1-x0)*(p[1]-y0)/(y1-y0)+x0: c=not c
    return c
def shell(b,T=.7):
    V,E_=[],[]; rim=[flat_((a,-74)) for a in range(0,360,3)]
    def loop_(pl):
        o=[]
        for p,q in zip(pl,pl[1:]+pl[:1]): k=max(1,int(math.dist(p,q)/2.6)); o+=[(p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k) for i in range(k)]
        o=[p for i,p in enumerate(o) if math.dist(p,o[i-1])>.05]; n0=len(V); V.extend(o); E_.extend((n0+i,n0+(i+1)%len(o)) for i in range(len(o)))
    for h in HOLES+[rim]: loop_(h)
    fixed=list(V); st=2.6; r=0
    while r<162:
        n=max(1,int(2*math.pi*math.sin(math.radians(max(r,.01)))*57.3/st)) if r else 1
        for i in range(n):
            a=2*math.pi*(i+.5*(int(r/st)%2))/n; p=(r*math.cos(a),r*math.sin(a))
            if all(abs(p[0]-q[0])>.9 or abs(p[1]-q[1])>.9 for q in fixed): V.append(p)
        r+=st
    vs,_,fs,*_=delaunay_2d_cdt([Vector(p) for p in V],E_,[],0,1e-5); keep=[]; edge={}
    for f in fs:
        c=(sum(vs[i].x for i in f)/3,sum(vs[i].y for i in f)/3)
        if math.hypot(*c)<164 and not any(pip(c,h) for h in HOLES): 
            f=list(f); f=f if cross(*[vs[i] for i in f])>0 else f[::-1]; keep.append(f)
            for i in range(3): e=(f[i],f[(i+1)%3]); edge[e]=1
    def P(i,rad): x,y=vs[i]; return Vector((0,0,SZ))+sdir(math.degrees(math.atan2(x,-y)),90-math.hypot(x,y))*rad
    bev=.05
    for f in keep: b.poly([P(i,SR) for i in f],G_); b.poly([P(i,SR-T) for i in f[::-1]],D_)
    for (i,j) in edge:
        if (j,i) not in edge: b.poly([P(j,SR),P(i,SR),P(i,SR-T),P(j,SR-T)],D_)
def vous(b,lon,lat,w,h,roll,ro,ri=5.2,tu=0,tv=0,mt=D_,n=5):  # block with a curved outer face; tu, tv slope the face
    d=sdir(lon,lat); e1=Vector((0,0,1)).cross(d).normalized(); e2=d.cross(e1); c,s=math.cos(math.radians(roll)),math.sin(math.radians(roll)); a1=e1*c+e2*s; a2=e2*c-e1*s
    P=lambda i,j,out:Vector((0,0,SZ))+(d+(a1*(i/n-.5)*w+a2*(j/n-.5)*h)/8.2*(1 if out else .86)).normalized()*((ro+tu*(i/n-.5)+tv*(j/n-.5)) if out else ri)
    for i in range(n):
        for j in range(n): b.poly([P(i,j,1),P(i+1,j,1),P(i+1,j+1,1),P(i,j+1,1)],mt)
        b.poly([P(i,0,0),P(i+1,0,0),P(i+1,0,1),P(i,0,1)],mt); b.poly([P(i+1,n,0),P(i,n,0),P(i,n,1),P(i+1,n,1)],mt); b.poly([P(0,i+1,0),P(0,i,0),P(0,i,1),P(0,i+1,1)],mt); b.poly([P(n,i,0),P(n,i+1,0),P(n,i+1,1),P(n,i,1)],mt)
def ball(b,c,rx,ry,rz,mt,cut=None,n=26):                    # ellipsoid, optionally sliced flat at height cut
    zs=[-1+2*k/n for k in range(n+1)]; pr=[(math.sin(math.pi*k/n),-math.cos(math.pi*k/n)) for k in range(n+1)]
    if cut is not None: pr=[(0,cut),(math.sqrt(1-cut*cut),cut)]+[p for p in pr if p[1]>cut+.02]
    for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
        for i in range(n*2):
            a0,a1=math.pi*i/n,math.pi*(i+1)/n; q=[(r0,z0,a0),(r0,z0,a1),(r1,z1,a1),(r1,z1,a0)]; q=q[1:] if r0<1e-6 else q[:3] if r1<1e-6 else q; b.poly([(c[0]+rx*r*math.cos(a),c[1]+ry*r*math.sin(a),c[2]+rz*z) for r,z,a in q],mt)
b=B(); b.col=(.5,.5,.5); shell(b); C0=Vector((0,0,SZ)); ball(b,C0,6.3,6.3,6.3,D_)
ball(b,C0+sdir(-72,-8)*5.7,3.1,3.1,3.1,D_,-.45); ball(b,C0+sdir(97,13)*5.7,2.75,2.75,2.15,G_); ball(b,C0+sdir(51,-3)*6.3,1.75,1.75,1.9,D_)
for q in ((38,9,3.3,2.6,-10,8.35,5.2,.5,0),(62,19,4.2,2.2,8,8.2,5.2,0,.6),(93,30,5,1.5,4,8.55),(27,-14,1.7,5.6,4,7.5),(37,-10,1.5,4.6,10,8.0),(68,-3,1.6,5.4,12,7.9,5.2,.4,0),(77,-5,1.3,4.8,20,8.4),(102,-10,6.4,1.4,-12,8.4,5.2,-.5,0),(104,-22,6.2,2.1,-18,7.8),
  (36,-34,3,4.4,14,8.1,5,.5,.4),(58,-33,3.4,3.6,-8,8.55,5,-.5,0),(82,-38,4,3.2,10,8.0,5,0,.8),(108,-39,3.6,3.4,-20,8.7,5,.6,0),(131,-34,3.1,3.8,24,8.1,5,0,-.7),(150,-22,3.4,3,10,8.6,5,.7,.3),(160,-4,2.4,4.2,-10,7.9),(55,-54,4,2.6,6,8.3),(92,-56,4.4,2.8,-6,8.5,5,.4,.5),(130,-52,3.6,2.8,14,8.2),
  (-77,-37,3.7,3.3,-12,8.75,5,-.3,.5),(-52,-45,3.6,2.8,-28,8.6,5,.4,0),(-103,-42,3.5,3.8,18,8.2,5,.6,0),(-72,-58,4.2,2.6,-10,8.45),(-40,-60,3,2.6,-30,8.2),(-88,-25,3.6,1.3,-16,8.5),(-112,-56,3,2.6,8,8.6)): vous(b,*q)
for i in range(8): vous(b,118+i*6.4,29-i*5.6,1.05,5.2-.25*i,28+i*11,8.75 if i%2 else 7.9,5.2,.3,0)
fr=[(-5.2,9.6),(-2.6,10.3),(.7,8.9),(.9,7.0),(-1.0,6.1),(-5.0,6.9)]; bk=[(x*.62+.2,8.0+(z-8)*.7) for x,z in fr]   # block hanging under the left side
P0_=[(x,-4.6+.18*(x+5),z) for x,z in fr]; P1_=[(x,1.4,z) for x,z in bk]; b.poly(P0_[::-1],D_); b.poly(P1_,D_)
for i in range(6): j=(i+1)%6; b.poly([P0_[i],P0_[j],P1_[j],P1_[i]],D_)
# foot: low spreading skirt, neck, a leg on the left, a lobe on the right
def sector_(b,prof,a0,a1,mt,n):
    for i in range(n):
        u,v=math.radians(a0+(a1-a0)*i/n),math.radians(a0+(a1-a0)*(i+1)/n)
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]): b.poly([(r0*math.cos(u),r0*math.sin(u),z0),(r0*math.cos(v),r0*math.sin(v),z0),(r1*math.cos(v),r1*math.sin(v),z1),(r1*math.cos(u),r1*math.sin(u),z1)],mt)
cone=[(9.8,-.4),(9.8,.5),(9.6,.6),(8.2,1.0),(6.8,1.7),(5.4,2.7),(4.2,3.9),(3.2,5.2),(2.55,6.4),(2.2,7.6),(2.2,9.2)]
sector_(b,cone,-95,170,G_,60); up=[(r+(.0 if z<.7 else .1),z+(0 if z<.7 else .32)) for r,z in cone]; sector_(b,up[:8],170,265,G_,24)
for a,s_ in ((170,1),(265,-1)):
    u=math.radians(a); f=lambda r,z:(r*math.cos(u),r*math.sin(u),z)
    for k in range(2,7): q=[f(*cone[k]),f(*up[k]),f(*up[k+1]),f(*cone[k+1])]; b.poly(q if s_>0 else q[::-1],D_); b.poly((q if s_>0 else q[::-1])[::-1],D_)
b.lathe([(2.9,4.6),(2.45,5.8),(2.3,7),(2.4,9.4)],28,D_)
def leg(b,p,q,r0,r1,mt,n=20):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.orthogonal().normalized(); w_=d.cross(u); K=8
    for k in range(K):
        t0,t1=k/K,(k+1)/K; c0,c1=p.lerp(q,t0),p.lerp(q,t1); ra,rb=r0+(r1-r0)*t0**1.6,r0+(r1-r0)*t1**1.6
        for i in range(n): a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; o=lambda a:u*math.cos(a)+w_*math.sin(a); b.poly([c0+o(a0)*ra,c0+o(a1)*ra,c1+o(a1)*rb,c1+o(a0)*rb],mt)
leg(b,(-1.0,-1.5,8.2),(-1.9,-1.9,4.0),1.0,1.32,G_); leg(b,(1.5,-.4,8.2),(2.55,-.7,3.9),.95,1.45,D_); ball(b,(2.0,-.6,6.6),1.15,1.15,1.4,D_)
b.out("SM_Sphere",True); place("SM_Sphere",fx,fy,P0+ZT,60)
