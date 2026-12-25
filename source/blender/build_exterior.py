"""Builds every exterior mesh at 1:1 and exports FBX + placements.json. Run: blender -b --factory-startup -P build_exterior.py"""
import hashlib, bmesh, bpy, sys, os, math, json, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, R)
import layout as L
DRAFT=os.environ.get("WTC_DRAFT"); OUT = DRAFT or os.path.join(R, "export"); HQSRC=os.environ.get("WTC_HQ") or os.path.normpath(os.path.join(R,"..","helper","ready","common-v2")); FT = L.FT; PL = []; STATS = {}; LT = []
bpy.ops.wm.read_factory_settings(use_empty=True)
HRDY=os.path.normpath(os.path.join(R,"..","helper","ready"))
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)

class B:
    """Polygon soup in feet, with box-projected UVs in metres."""
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.names=[]; s.c=[]; s.nn=[]; s.uv={}; s.col=(.5,.5,.5)
    def mi(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def poly(s, pts, mt, nrm=None, uv=None):
        if uv: s.uv[len(s.f)]=uv
        i=len(s.v); s.v+= [tuple(p) for p in pts]; s.f.append(tuple(range(i,i+len(pts)))); s.m.append(s.mi(mt)); s.c.append(s.col); s.nn.append(nrm)
    def box(s, x0,y0,z0,x1,y1,z1, mt, skip=""):
        if x0>x1:x0,x1=x1,x0
        if y0>y1:y0,y1=y1,y0
        a,b,c,d=(x0,y0),(x1,y0),(x1,y1),(x0,y1)
        for n,(p,q) in dict(S=(a,b),E=(b,c),N=(c,d),W=(d,a)).items():
            if n not in skip: s.poly([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mt)
        if "T" not in skip: s.poly([(*a,z1),(*b,z1),(*c,z1),(*d,z1)],mt)
        if "B" not in skip: s.poly([(*d,z0),(*c,z0),(*b,z0),(*a,z0)],mt)
    def cap(s, pts, z, mt, up=True):
        P=ccw(pts); V=[Vector((x,y,0)) for x,y in P]
        for t in tessellate_polygon([V]):
            q=[P[k] for k in t]
            if (cross(*q)>0)!=up: q=q[::-1]
            s.poly([(x,y,z) for x,y in q],mt)
    def wall(s, pts, z0, z1, mt):
        P=ccw(pts)
        for p,q in zip(P,P[1:]+P[:1]): s.poly([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mt)
    def prism(s, pts, z0, z1, side, top=None): s.wall(pts,z0,z1,side); s.cap(pts,z1,top or side)
    def lathe(s, prof, n, mt, cx=0, cy=0):              # turned piece with a round look: normals run on along the profile where it bends less than 50 degrees
        n=n if n<9 else max(n,16) if n<16 else max(n,24) if n<24 else n; sn=[]
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]): l=math.hypot(r1-r0,z1-z0) or 1; sn.append(((z1-z0)/l,-(r1-r0)/l))
        m=len(sn); jo=lambda i,k: sn[i] if not 0<=k<m or sn[i][0]*sn[k][0]+sn[i][1]*sn[k][1]<.643 else (sn[i][0]+sn[k][0],sn[i][1]+sn[k][1])
        for i in range(n):
            a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; C0,S0,C1,S1=math.cos(a0),math.sin(a0),math.cos(a1),math.sin(a1)
            for j,((r0,z0),(r1,z1)) in enumerate(zip(prof,prof[1:])):
                q=[(cx+r0*C0,cy+r0*S0,z0),(cx+r0*C1,cy+r0*S1,z0),(cx+r1*C1,cy+r1*S1,z1),(cx+r1*C0,cy+r1*S0,z1)]; A,E=jo(j,j-1),jo(j,j+1); w=[(A[0]*C0,A[0]*S0,A[1]),(A[0]*C1,A[0]*S1,A[1]),(E[0]*C1,E[0]*S1,E[1]),(E[0]*C0,E[0]*S0,E[1])]
                if r0==0: q=q[1:]; w=w[1:]
                elif r1==0: q=q[:3]; w=w[:3]
                s.poly(q,mt,w)
    def out(s, name, smooth=False, collide=True, maxd=0, seed=False):
        me=bpy.data.meshes.new(name); me.from_pydata([(x*FT,y*FT,z*FT) for x,y,z in s.v],[],s.f)
        for n in s.names: me.materials.append(mat(n))
        uv=me.uv_layers.new(name="UV"); ca=me.color_attributes.new("Col","BYTE_COLOR","CORNER")
        for p in me.polygons:
            p.material_index=s.m[p.index]; p.use_smooth=smooth; n=p.normal; ax=max(range(3),key=lambda k:abs(n[k]))
            for li in p.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co; ca.data[li].color=(*s.c[p.index],1)
                uv.data[li].uv=(c.y,c.z) if ax==0 else (c.x,c.z) if ax==1 else (c.x,c.y)
            if p.index in s.uv:
                for li,q in zip(p.loop_indices,s.uv[p.index]): uv.data[li].uv=q
        ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
        if any(s.nn) and not smooth:
            ns=[]
            for p in me.polygons:                       # one normal for the face, or one per corner; a face drawn inside out turns its normals too
                k=s.nn[p.index]
                if not k: ns+=[tuple(p.normal)]*p.loop_total
                elif isinstance(k[0],(int,float)): ns+=[k]*p.loop_total
                else: sg=1 if sum(p.normal.dot(Vector(q)) for q in k)>=0 else -1; ns+=[tuple(Vector(q).normalized()*sg) for q in k]
            me.normals_split_custom_set(ns)
        if smooth:                                          # weld the quads, keep edges over 40 deg crisp
            bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(40))
        me.validate(); STATS[name]=dict(hash=hashlib.md5(repr((s.v,s.f,s.m,s.names,s.c,s.nn,s.uv,smooth)).encode()).hexdigest(),tris=sum(len(p.vertices)-2 for p in me.polygons),collide=collide,maxd=maxd,seed=seed,mats=list(s.names)); return ob
RP=random.Random(3)
def rc(): return (RP.random(),RP.random(),RP.random())
def cross(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def ccw(p):
    A=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); return list(p) if A>0 else list(p)[::-1]
def place(mesh,x=0,y=0,z=0,yaw=0,s=1,g=None): PL.append(dict(mesh=mesh,x=x*FT,y=y*FT,z=z*FT,yaw=yaw,s=s,**(dict(g=g) if g else {})))   # g: only with this theme (summer, xmas) or when the festive lights are on (lights)

# ---------- TOWERS. One face, looking north at the south face: wall runs along x, outside is -y. Plane y=0 = column reference line.
W=L.T_REF/2; XC=[(i-29)*L.COL_SP for i in range(59)]; CW=L.CLAD_W/2; FRONT=-1.0; GLASS=.34; SPY=.12; JZ=L.SPANDREL_TOP; JG=.028
# Cover profile read from photos S9/S10: two flat flanges, a recessed channel, a thin raised rail in it (depths C). Spandrel sits near the inner face of the 14 in box column.
def cover_pts(w,F,back):
    c,d=.30*w/.9167,.11; return [(-w,back),(-w,F+.07),(-w+.06,F),(-c,F),(-c,F+d),(-.07,F+d),(-.07,F+.035),(.07,F+.035),(.07,F+d),(c,F+d),(c,F),(w-.06,F),(w,F+.07),(w,back)]
def reveal(b,x,z0,z1,y0,y1,sg,gc):                        # side of a cover beside a window: carries the window's own colour seed and bay number, so by night it glows only when that room is lit
    k=b.col; b.col=gc; u=lambda y:(x+sg*(CW+.15+.5*(GLASS-y)/(GLASS-FRONT)))*FT; b.poly([(x+sg*CW,y0,z0),(x+sg*CW,y1,z0),(x+sg*CW,y1,z1),(x+sg*CW,y0,z1)],"AlumReveal",None,((u(y0),z0*FT),(u(y1),z0*FT),(u(y1),z1*FT),(u(y0),z1*FT))); b.col=k
def cover(b,x,z0,z1,w=None,F=FRONT,back=GLASS,x1=None,w1=None,gc=None):
    w=w or CW; w1=w1 or w; x1=x if x1 is None else x1; p=cover_pts(w,F,back); q=cover_pts(w1,F,back)
    for k in range(len(p)-1):
        if gc and k in (0,len(p)-2): reveal(b,x,z0,z1,p[k][1],p[k+1][1],1 if k else -1,gc); continue
        b.poly([(x+p[k][0],p[k][1],z0),(x+p[k+1][0],p[k+1][1],z0),(x1+q[k+1][0],q[k+1][1],z1),(x1+q[k][0],q[k][1],z1)],"BaseSteel" if F<FRONT and 3<k<9 else "Aluminium")
def joint(b,x,z,w,F=FRONT,h=JG):
    for p,q in (((-w+.03,-.92),(.92,w-.03)) if w>1.3 else ((-w+.03,w-.03),)): b.poly([(x+p,F+.07,z-h),(x+q,F+.07,z-h),(x+q,F+.07,z+h),(x+p,F+.07,z+h)],"Joint")
def corner(b,z0,z1,F=FRONT):
    c=L.T_CHAMFER; b.col=rc(); a0=(W-c+CW*.4,F); a1=(W-F,c-CW*.4); b.poly([(*a0,z0+JG),(*a1,z0+JG),(*a1,z1-JG),(*a0,z1-JG)],"Aluminium")
    e=.06; b.poly([(a0[0]-e,a0[1]+e,z1-.1),(a1[0]-e,a1[1]+e,z1-.1),(a1[0]-e,a1[1]+e,z1+.1),(a0[0]-e,a0[1]+e,z1+.1)],"Joint")
    b.poly([(a0[0]-1.2,a0[1]+1.3,z0),(a0[0],a0[1],z0),(a0[0],a0[1],z1),(a0[0]-1.2,a0[1]+1.3,z1)],"Aluminium")
def face(h,kind,lod=0):
    global CW
    cw0=CW                                                   # floor 107 keeps the same covers as every other floor outside, so the facade runs through (v1.1); its published 28 in windows show only in the wider glass behind
    b=B(); zs=h-(L.SPANDREL-L.SPANDREL_TOP); xs=XC[0]-CW; xe=XC[-1]+CW; gc=b.col if kind=="office" else None; pane="TowerGlass" if kind=="office" else "ShopGlass"; solid=kind!="mech"
    if solid:                                      # spandrel, sill, glass, slim window frame
        for z0,z1 in ((0,L.SPANDREL_TOP),(zs,h)): b.poly([(xs,SPY,z0),(xe,SPY,z0),(xe,SPY,z1),(xs,SPY,z1)],"SpandrelMetal")
        b.poly([(xs,SPY,L.SPANDREL_TOP),(xe,SPY,L.SPANDREL_TOP),(xe,GLASS,L.SPANDREL_TOP),(xs,GLASS,L.SPANDREL_TOP)],"SpandrelMetal")
        b.poly([(xs,GLASS,L.SPANDREL_TOP),(xe,GLASS,L.SPANDREL_TOP),(xe,GLASS,zs),(xs,GLASS,zs)],pane)
        if not lod:
            for z0,z1 in ((L.SPANDREL_TOP,L.SPANDREL_TOP+.12),(zs-.12,zs)): b.poly([(xs,GLASS-.06,z0),(xe,GLASS-.06,z0),(xe,GLASS-.06,z1),(xs,GLASS-.06,z1)],"DarkMetal")
    else:
        n=int(h/.75)//(3 if lod else 1)
        for i in range(n):
            z=i*h/n; b.poly([(xs,SPY,z),(xe,SPY,z),(xe,GLASS+.3,z+h/n),(xs,GLASS+.3,z+h/n)],"Louvre")
    for x in XC:                                            # one-storey covers (S11), joint at sill level (level C)
        b.col=rc()
        if lod:
            e=.07; p=[(x-CW,GLASS),(x-CW,FRONT+e),(x-CW+e,FRONT),(x+CW-e,FRONT),(x+CW,FRONT+e),(x+CW,GLASS)]
            for j_,(q,r) in enumerate(zip(p,p[1:])):
                if gc and j_ in (0,4): reveal(b,x,JZ,h+JZ,q[1],r[1],1 if j_ else -1,gc); continue
                b.poly([(*q,JZ),(*r,JZ),(*r,h+JZ),(*q,h+JZ)],"Aluminium")
        else: cover(b,x,JZ+JG,h+JZ-JG,gc=gc); joint(b,x,JZ,CW)
    corner(b,JZ,h+JZ); CW=cw0; return b
def pane(h):                                                # reflecting glass in front of the floors one can visit. One-sided: from outside the same glass as every floor, from inside it is not there. Casts no shadow
    b=B(); zs=h-(L.SPANDREL-L.SPANDREL_TOP); y=GLASS-.03; xs,xe=XC[0]-CW,XC[-1]+CW; b.poly([(xs,y,L.SPANDREL_TOP),(xe,y,L.SPANDREL_TOP),(xe,y,zs),(xs,y,zs)],"TowerGlass"); return b
heights={}; OPEN=((96,100,106),(97,))
for f in range(9,110):
    h=round(L.FL[f+1]-L.FL[f],3); k="mech" if f in L.MECH else "wide" if f==107 else "office"; heights.setdefault((k,h),[]).append(f)
for (k,h),fl in heights.items():
    n=f"SM_Tower_{k}_{int(round(h*100))}"; face(h,k).out(n,collide=False,seed=True); face(h,k,1).out(n+"_LOD1",collide=False)
    if k=="office" and any(f in OPEN[0]+OPEN[1] for f in fl): face(h,"clear").out(n.replace("office","clear"),collide=False,seed=True); face(h,"clear",1).out(n.replace("office","clear")+"_LOD1",collide=False)
    if k=="wide" or any(f in OPEN[0]+OPEN[1] for f in fl): pane(h).out(f"SM_TowerPane_{int(round(h*100))}",collide=False,seed=True)
    for ti,(cx,cy) in enumerate((L.T1,L.T2)):
        for f in fl:
            if k=="wide" or f in OPEN[ti]: [place(f"SM_TowerPane_{int(round(h*100))}",cx+W*math.sin(math.radians(90*r)),cy-W*math.cos(math.radians(90*r)),L.FL[f],90*r) for r in range(4)]
            n=f"SM_Tower_{'clear' if k=='office' and f in OPEN[ti] else k}_{int(round(h*100))}"
            for r in range(4):
                a=math.radians(90*r); place(n,cx+W*math.sin(a),cy-W*math.cos(a),L.FL[f],90*r)
# Base face, street level to floor 9. Lower column, arched bands, transom and joint heights measured on photo S10 (23.2 px per ft); tree levels from drawings
TR=L.TREE; F0=FRONT-.35; BK=1.4; DO=8.0; BANDS=[(16.6,L.PLAZA,0,0),(37.9,41.5,.55,-.4)]; JOINTS=(19.2,40.0,55.0); GP=1.0; DOORS={6:"swing",7:"rev",8:"swing",9:"swing",10:"rev",11:"swing"}
def base_face(street=False,gap=()):                                # street=True: doors at Concourse level (S8), none at plaza level
    b=B(); H9=L.FL[9]; hw=TR["col_w"]/2; ct,st=TR["col_top"],TR["spread_top"]; F=F0; bx=[(i-9)*10. for i in range(19)]
    prof=[(-hw,BK),(-hw,F+.08),(-hw+.08,F),(-.9,F),(-.9,F+.35)]
    for x in (-.45,0,.45): prof+=[(x-.07,F+.35),(x-.07,F+.12),(x+.07,F+.12),(x+.07,F+.35)]
    prof+=[(.9,F+.35),(.9,F),(hw-.08,F),(hw,F+.08),(hw,BK)]
    f=lambda t:(lambda u:u*u*(3-2*u))(max(0,min(1,t))**1.7); mx=1.05
    for x in bx:
        zs=[0]+list(JOINTS)+[ct]
        for z0,z1 in zip(zs,zs[1:]):                        # straight shaft with polished flutes
            b.col=rc(); g1=0 if z1==ct else JG; g0=JG if z0 else 0
            for p,q in zip(prof,prof[1:]): b.poly([(x+p[0],p[1],z0+g0),(x+q[0],q[1],z0+g0),(x+q[0],q[1],z1-g1),(x+p[0],p[1],z1-g1)],"BaseSteel" if abs(p[0])<=.9 and abs(q[0])<=.9 else "Aluminium")
            if g1: joint(b,x,z1,hw,F)
        N=18; b.col=rc()
        for i in range(N):                                  # three branches, the outer two swing out to the 3 ft 4 in pitch
            t0,t1=i/N,(i+1)/N; z0,z1=ct+(st-ct)*t0,ct+(st-ct)*t1; w0,w1=CW+(mx-CW)*t0,CW+(mx-CW)*t1
            for sx in (-1,1): cover(b,x+sx*(.583+2.75*f(t0)),z0,z1,w0,F,BK,x+sx*(.583+2.75*f(t1)),w1)
            cover(b,x,z0,z1,w0,F+.03,BK,x,w1)
    YI=2.1                                                  # inside: marble-faced columns that flare into pointed arches (photo S35)
    for x in bx:
        zs=[(0,hw+.06),(ct,hw+.06)]+[(ct+(st-ct)*i/18,.583+2.75*f(i/18)+CW+(mx-CW)*i/18+.05) for i in range(1,19)]; b.col=rc()
        for (z0,w0),(z1,w1) in zip(zs,zs[1:]):
            b.poly([(x+w0,YI,z0),(x-w0,YI,z0),(x-w1,YI,z1),(x+w1,YI,z1)],"LobbyMarble"); b.poly([(x-w0,BK+.03,z0),(x+w0,BK+.03,z0),(x+w1,BK+.03,z1),(x-w1,BK+.03,z1)],"Aluminium")
            b.poly([(x+w0,GP+.02,z0),(x+w0,YI,z0),(x+w1,YI,z1),(x+w1,GP+.02,z1)],"LobbyMarble"); b.poly([(x-w0,YI,z0),(x-w0,GP+.02,z0),(x-w1,GP+.02,z1),(x-w1,YI,z1)],"LobbyMarble")
    xc_=95.; b.col=rc(); b.poly([(W-YI,W-xc_,0),(xc_,YI,0),(xc_,YI,st),(W-YI,W-xc_,st)],"LobbyMarble")
    for sx in (-1,1): q=[(sx*xc_,YI,0),(sx*xc_,GP-.1,0),(sx*xc_,GP-.1,st),(sx*xc_,YI,st)]; b.poly(q if sx<0 else q[::-1],"LobbyMarble")
    b.poly([(-95.,GP,L.PLAZA-.01),(95.,GP,L.PLAZA-.01),(95.,YI+.2,L.PLAZA-.01),(-95.,YI+.2,L.PLAZA-.01)],"LobbyFloor"); b.poly([(-95.,YI+.2,L.PLAZA-1.5),(95.,YI+.2,L.PLAZA-1.5),(95.,GP,L.PLAZA-1.5),(-95.,GP,L.PLAZA-1.5)],"CeilingPanel")
    for sx in (-1,1):
        for x in (sx*(90+6+8/12),):
            for z0,z1 in zip([0]+list(JOINTS),list(JOINTS)+[st]): b.col=rc(); cover(b,x,z0+JG,z1-JG,CW,F,BK); joint(b,x,z1,CW,F)
    zj=(st+H9)/2
    for x in XC:                                            # screen of covers in front of the mechanical floors, wider at the bottom
        for z0,z1,w0,w1 in ((st,zj,mx,mx),(zj,H9-5.5,mx,mx),(H9-5.5,H9+JZ,mx,CW)): b.col=rc(); cover(b,x,z0+JG,z1-JG,w0,F+.35*(z0>H9-6),GLASS,x,w1); joint(b,x,z1,w1,F)
    xs,xe=XC[0]-CW,XC[-1]+CW; n=int((H9-st)/.75)
    for i in range(n):
        z=st+i*(H9-st)/n; dz=(H9-st)/n; b.poly([(xs,SPY,z),(xe,SPY,z),(xe,GLASS+.3,z+dz),(xs,GLASS+.3,z+dz)],"Louvre")
    b.poly([(xs,SPY,H9),(xe,SPY,H9),(xe,SPY,H9+.02),(xs,SPY,H9+.02)],"SpandrelMetal"); b.poly([(xs,GP+.6,st),(xe,GP+.6,st),(xe,F+.5,st),(xs,F+.5,st)],"CeilingPanel")
    bays=[(bx[i]+hw-.05,bx[i+1]-hw+.05,i) for i in range(18)]+[(-96.1,-91.4,-1),(91.4,96.1,-1)]
    for x0,x1,i in bays:
        d=i in DOORS; lo=DO if d and street else 0; hi=L.PLAZA+(DO if d and not street else 0)
        for z0,z1 in ((lo,17),(hi,38.2),(41,st)):
            if i in gap and z1==17: continue                 # passage to the hotel
            b.poly([(x0,GP,z0),(x1,GP,z0),(x1,GP,z1),(x0,GP,z1)],"LobbyGlass")
        b.box(x0,GP-.18,54.45,x1,GP+.12,54.75,"BrushedSteel","EW"); b.box(x0,GP-.12,41.1,x0+.12,GP+.05,st,"DarkMetal","TB"); b.box(x1-.12,GP-.12,41.1,x1,GP+.05,st,"DarkMetal","TB")
        for zb,zt,ab,at in BANDS:                           # panel at plaza floor level; band with arched edges above
            b.col=rc(); K=10 if ab else 1; y=F+.5
            for k in range(K):
                u0,u1=2*k/K-1,2*(k+1)/K-1; X=lambda u:(x0+x1)/2+(x1-x0)/2*u; lo_=lambda u:zb+ab*(1-u*u); up=lambda u:zt+at*(1-u*u)
                b.poly([(X(u0),y,lo_(u0)),(X(u1),y,lo_(u1)),(X(u1),y,up(u1)),(X(u0),y,up(u0))],"BasePanel"); b.poly([(X(u0),1.8,lo_(u0)),(X(u1),1.8,lo_(u1)),(X(u1),y,lo_(u1)),(X(u0),y,lo_(u0))],"Aluminium")
                b.poly([(X(u0),y,up(u0)),(X(u1),y,up(u1)),(X(u1),1.8,up(u1)),(X(u0),1.8,up(u0))],"Aluminium"); b.poly([(X(u1),1.8,lo_(u1)),(X(u0),1.8,lo_(u0)),(X(u0),1.8,up(u0)),(X(u1),1.8,up(u1))],"LobbyMarble")
        for zf,open_ in ((0,d and street),(L.PLAZA,d and not street)):
            if i in gap and zf==0: continue
            if open_: b.box(x0,GP-.35,zf+DO-.35,x1,GP+.35,zf+DO,"BrushedSteel","EW")
            else: b.box(x0,GP-.12,zf,x1,GP+.12,zf+.35,"BrushedSteel","EWB"); b.box(x0,GP+1.4,zf+3.4,x1,GP+1.55,zf+3.55,"BrushedSteel","EW")
    c=L.T_CHAMFER
    for z0,z1 in zip([0]+list(JOINTS)+[st,zj],list(JOINTS)+[st,zj,H9+JZ]): corner(b,z0,z1,F)
    b.poly([(W-c-.5,F,0),(W-c+.4,F,0),(W-c+.4,F,H9+JZ),(W-c-.5,F,H9+JZ)],"Aluminium"); b.poly([(W-F-.02,c-.4,0),(W-F-.02,c+.5,0),(W-F-.02,c+.5,H9+JZ),(W-F-.02,c-.4,H9+JZ)],"Aluminium")
    return b
base_face().out("SM_Tower_Base",seed=True); base_face(False,(7,8)).out("SM_Tower_BaseHotel",seed=True); base_face(True).out("SM_Tower_BaseStreet",seed=True)
# Entrance doors (photo S10: revolving doors alternate with swing doors; sizes C). No collision, so the player can walk through.
b=B(); R_=3.15; b.lathe([(R_+.15,7.2),(R_+.15,DO-.05),(0,DO-.05)],36,"BrushedSteel"); b.lathe([(0,7.2),(R_+.15,7.2)],36,"DarkMetal")
for sgn in (0,180):
    A_=[math.radians(sgn+a) for a in range(-48,49,12)]
    for a0,a1 in zip(A_,A_[1:]): b.poly([(R_*math.cos(a0),R_*math.sin(a0),.25),(R_*math.cos(a1),R_*math.sin(a1),.25),(R_*math.cos(a1),R_*math.sin(a1),7.2),(R_*math.cos(a0),R_*math.sin(a0),7.2)],"ShopGlass")
    for a in (A_[0],A_[-1]): b.lathe([(.11,0),(.11,7.2)],8,"BrushedSteel",R_*math.cos(a),R_*math.sin(a))
for a in (25,115,205,295):
    c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a)); o=lambda r,t:(r*c_-t*s_,r*s_+t*c_)
    b.poly([(*o(.2,0),.5),(*o(2.8,0),.5),(*o(2.8,0),6.8),(*o(.2,0),6.8)],"ShopGlass")
    for z0,z1 in ((.05,.75),(6.8,7.15),(3.3,3.45)): b.prism([o(.1,-.07),o(2.95,-.07),o(2.95,.07),o(.1,.07)],z0,z1,"BrushedSteel")
    b.prism([o(2.8,-.07),o(2.95,-.07),o(2.95,.07),o(2.8,.07)],.05,7.15,"BrushedSteel")
b.lathe([(.12,0),(.12,7.2)],10,"BrushedSteel"); b.out("SM_RevolvingDoor",True,False)
b=B()
for sx in (-1,1):                                           # pair of glass leaves, held open
    b.box(sx*3.2,-.2,0,sx*3.5,.2,DO,"BrushedSteel","TB"); a=math.radians(78); o=lambda r,t:(sx*(3.2-r*math.cos(a)-t*math.sin(a)),r*math.sin(a)-t*math.cos(a))
    b.poly([(*o(.2,0),.8),(*o(2.8,0),.8),(*o(2.8,0),6.8),(*o(.2,0),6.8)],"ShopGlass")
    for q0,q1,z0,z1 in ((0,3,.05,.8),(0,3,6.8,7.1),(0,.2,.05,7.1),(2.8,3,.05,7.1),(2.3,2.4,2.8,4.4)): b.prism(ccw([o(q0,-.07),o(q1,-.07),o(q1,.07),o(q0,.07)]),z0,z1,"BrushedSteel")
b.box(-3.2,-.2,7.1,3.2,.2,DO,"BrushedSteel"); b.out("SM_SwingDoors",collide=False)
# Crown (floor 110 to roof)
b=B()
for x in XC: b.col=rc(); cover(b,x,JZ+JG,10); joint(b,x,JZ,CW); b.col=rc(); cover(b,x,10+JG*2,19); joint(b,x,10+JG,CW)
b.poly([(XC[0]-CW,SPY,0),(XC[-1]+CW,SPY,0),(XC[-1]+CW,SPY,21),(XC[0]-CW,SPY,21)],"Louvre")
b.box(XC[0]-CW,FRONT-.1,18.5,XC[-1]+CW,1.5,21,"Aluminium","B"); corner(b,JZ,21); b.out("SM_Tower_Crown",collide=False,seed=True)
oc=[(sx*x,sy*y) for sx,sy,o in ((1,-1,0),(1,1,1),(-1,1,0),(-1,-1,1)) for x,y in (((W-7,W),(W,W-7)) if not o else ((W,W-7),(W-7,W)))]
def roof(name,hole=None):                                  # perimeter 1365.9, falling to 1361.8 at the inner square, rising to 1367 at the mast (heights over the 1368 parapet of 1 WTC)
    b=B(); q=lambda h,z:[(-h,-h,z),(h,-h,z),(h,h,z),(-h,h,z)]; rings=[(q(100.,-2.1)),(q(86.4,-2.1)),(q(46.7,-6.2)),(q(9.,-1.))]
    for A_,B_ in zip(rings,rings[1:]):
        for i in range(4):
            j=(i+1)%4; P_=[A_[i],A_[j],B_[j],B_[i]]
            if hole and i==2 and A_[0][2]==-2.1 and B_[0][2]==-6.2:      # north slope of 2 WTC: opening for the escalators
                x0,x1,y0,y1=hole; zy=lambda y:-6.2+(y-46.7)/39.7*4.1; xb=lambda y:y
                for xa,xc,ya,yc in ((None,None,y1,86.4),(None,None,46.7,y0),(None,x0,y0,y1),(x1,None,y0,y1)):
                    if yc-ya<.02: continue
                    l0,l1=(-xb(ya) if xa is None else xa),(xb(ya) if xc is None else xc); u0,u1=(-xb(yc) if xa is None else xa),(xb(yc) if xc is None else xc); b.poly([(l0,ya,zy(ya)),(l1,ya,zy(ya)),(u1,yc,zy(yc)),(u0,yc,zy(yc))],"RoofTan")
            else: b.poly(P_,"RoofTan")
    b.poly(q(9.,-1.),"RoofTan"); b.cap(oc,-2.12,"RoofTan") if False else None
    for a_,c_,z0,z1,mt in ((86.9,86.4,-2.1,-1.1,"PlanterStone"),(93.2,92.9,-2.1,-1.9,"DarkMetal"),(97.6,97.3,-2.1,-1.9,"DarkMetal")):    # kerb and the two rails of the window-washing machine
        for x0,y0,x1,y1 in ((-a_,-a_,a_,-c_),(-a_,c_,a_,a_),(-a_,-c_,-c_,c_),(c_,-c_,a_,c_)): b.box(x0,y0,z0,x1,y1,z1,mt,"B")
    b.out(name)
roof("SM_Tower_Roof"); roof("SM_Tower_Roof2",(-10.,72.,47.,63.))
b=B(); b.lathe([(9,0),(9,18),(5,18),(4.4,120),(3.2,121),(2.8,230),(1.6,231),(1.2,320),(.4,321),(.3,360),(0,360)],16,"AntennaWhite")
for z in range(30,310,20): b.lathe([(6.5 if z<120 else 4.6 if z<230 else 2.8,z),(6.5 if z<120 else 4.6 if z<230 else 2.8,z+6)],12,"AntennaRed" if (z//20)%2 else "AntennaWhite")
for z in (121,231,321,358): b.lathe([(0,z),(2.2 if z<200 else 1.2,z+.4),(2.2 if z<200 else 1.2,z+2.2),(0,z+2.6)],10,"BeaconRed")
b.out("SM_Antenna",True,False)
for (cx,cy),top,sr in ((L.T1,L.ROOF1,3),(L.T2,L.ROOF2,0)):
    for r in range(4):
        a=math.radians(90*r); p=(cx+W*math.sin(a),cy-W*math.cos(a)); place("SM_Tower_BaseStreet" if r==sr else "SM_Tower_BaseHotel" if sr and r==0 else "SM_Tower_Base",*p,0,90*r)
        for i,k in DOORS.items(): x=(i-9)*10+5; place("SM_RevolvingDoor" if k=="rev" else "SM_SwingDoors",p[0]+x*math.cos(a)-GP*math.sin(a),p[1]+x*math.sin(a)+GP*math.cos(a),0 if r==sr else L.PLAZA,90*r)
        place("SM_Tower_Crown",*p,L.FL[110]-(L.ROOF1-top),90*r)
    place("SM_Tower_Roof" if sr else "SM_Tower_Roof2",cx,cy,top,0 if sr else 90)
for cx,cy in (L.T1,L.T2):
    for r in range(4):
        for d in (-55,0,55): a=math.radians(90*r); o=W+14; LT.append(dict(k="spill",p=(cx+o*math.sin(a)+d*math.cos(a),cy-o*math.cos(a)+d*math.sin(a),L.PLAZA+12)))
place("SM_Antenna",*L.T1,L.ROOF1-1)
# 2 WTC rooftop platform: see upper.py
exec(compile(open(os.path.join(R,"blender","lifts.py"),encoding="utf-8").read(),"lifts.py","exec"))
# ---------- LOBBIES. Plan from NCSTAR 1-7 Fig 2-4 and Table 2-2 (0.357 ft/px), drawn for 1 WTC; 2 WTC is the same plan turned 90 deg. Finishes and heights marked C are estimates.
def arc(cx,cy,r,a0,a1,n=8): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*k/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
b=B(); b.cap([(x*.985,y*.985) for x,y in oc],0.02,"LobbyFloor"); CEIL=72.5; MZ=L.PLAZA; IN=W-2.2
b.cap(oc,CEIL,"CeilingPanel",False)
def door(x0,y0,x1,y1,h=9): elevator(x0,y0,x1,y1,h)
def elevator(x0,y0,x1,y1,h):                                # two leaves, centre seam, dark jamb
    alongx=(x1-x0)>(y1-y0); L0,L1=(x0,x1) if alongx else (y0,y1); q=.35; m_=(L0+L1)/2
    bx_=lambda a,c,z0,z1,g,mt:b.box(a,y0-g,z0,c,y1+g,z1,mt,"B") if alongx else b.box(x0-g,a,z0,x1+g,c,z1,mt,"B")
    for a,c in ((L0-q,L0),(L1,L1+q)): bx_(a,c,0,h+q,.09,"DarkMetal")
    bx_(L0,L1,h,h+q,.09,"DarkMetal"); bx_(L0,L1,0,h,-.04,"Joint"); bx_(L0+.02,m_-.02,.04,h-.03,0,"BrushedSteel"); bx_(m_+.02,L1-.02,.04,h-.03,0,"BrushedSteel")
# core: north block with four local-elevator alcoves, hall, south block
EXC=[-65.5+(k+.5)*131/12 for k in range(12)]; b.box(-67,23,0,67,42.5,CEIL,"Marble","TBN"); b.box(-67,-42.5,0,67,-23,CEIL,"Marble","TBS"); cabwall(b,"x",42.5,-67,67,0,CEIL,"Marble",1,EXC); cabwall(b,"x",-42.5,-67,67,0,CEIL,"Marble",-1,EXC)
b.box(-67,-23,MZ+12,67,-6.8,CEIL,"Marble",""); b.box(-66.9,-22.9,MZ+11.96,66.9,-6.9,MZ+11.99,"CeilingPanel","T")
al=[(-58,-49),(-32,-22),(21,31),(47,57)]; xs_=[-67]+[v for a_ in al for v in a_]+[67]
for k in range(0,len(xs_),2): b.box(xs_[k],-6.8,0,xs_[k+1],23,CEIL,"Marble","TB")
for x0,x1 in al:
    b.box(x0,-6.8,12,x1,23,CEIL,"Marble","T")
    for y in (-2,7,16): door(x0-.05,y,x0+.15,y+5); door(x1-.15,y,x1+.05,y+5); b.box((x0+x1)/2-1,y+1.5,11.8,(x0+x1)/2+1,y+3.5,11.95,"LightPanel","T")
b.box(-67,-23,MZ-1.5,67,-6.8,MZ,"LobbyFloor")
for x in range(-60,61,12): b.box(x-1,-16,MZ-1.7,x+1,-14,MZ-1.55,"LightPanel","T")
for sgn,yf in ((1,42.5),(-1,-42.5)):                       # express-elevator fronts between marble fins
    for k in range(13):
        x=-65.5+k*131/12
        if abs(x)>3: b.box(x-.8,yf,0,x+.8,yf+sgn*4,CEIL,"Marble","TB")
    for x in EXC:
        for tw in (1,2): cab(tw,0,x,yf,0,90*sgn)
# mezzanine ring: open voids north and south of the core, slot for the escalators on the Concourse side
R0=30; void=[(-67,-42.5)]+arc(-67+R0,-80+R0,R0,180,270)+arc(67-R0,-80+R0,R0,270,360)+[(67,-42.5),(67,42.5)]+arc(67-R0,80-R0,R0,0,90)+arc(-67+R0,80-R0,R0,90,180)+[(-67,42.5)]
EX0,EX1,EY0,EY1=74,85,-8,36; slot=[(EX0,EY0),(EX1,EY0),(EX1,EY1),(EX0,EY1)]; ring=[(x*IN/W,y*IN/W) for x,y in oc]
def holed(outer,hs,z,mt,up):
    P=[Vector((x,y,0)) for x,y in ccw(outer)]; H_=[[Vector((x,y,0)) for x,y in ccw(h)[::-1]] for h in hs]; al_=P+[v for h in H_ for v in h]
    for t in tessellate_polygon([P]+H_):
        q=[(al_[k].x,al_[k].y) for k in t]
        if (cross(*q)>0)!=up: q=q[::-1]
        b.poly([(*c,z) for c in q],mt)
holed(ring,[void,slot],MZ,"LobbyFloor",True); holed(ring,[void,slot],MZ-1.5,"CeilingPanel",False)
def rail(pts,z,closed=False):
    pts=list(pts)+([pts[0]] if closed else [])
    for p,q in zip(pts,pts[1:]):
        b.poly([(*p,z-1.5),(*q,z-1.5),(*q,z),(*p,z)],"Marble"); b.poly([(*q,z-1.5),(*p,z-1.5),(*p,z),(*q,z)],"Marble")
        ln=math.dist(p,q)
        if ln<.05: continue
        ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln; o=lambda s,t:(p[0]+ux*s-uy*t,p[1]+uy*s+ux*t); r=[o(0,-.12),o(ln,-.12),o(ln,.12),o(0,.12)]
        b.prism(r,z+3.25,z+3.5,"BrushedSteel"); b.wall([o(0,-.03),o(ln,-.03),o(ln,.03),o(0,.03)],z+.2,z+3.1,"ShopGlass")
        for k in range(max(1,int(ln//5))): c=o(k*5,0); b.box(c[0]-.1,c[1]-.1,z,c[0]+.1,c[1]+.1,z+3.3,"BrushedSteel","TB")
n_=len(void)//2; rail(void[:n_],MZ); rail(void[n_:],MZ); rail([(EX0,EY1),(EX0,EY0),(EX1,EY0),(EX1,EY1)],MZ)
for x,y in [(x,y) for x in range(-95,96,10) for y in range(-95,96,10)]:
    if (abs(x)>70 or abs(y)>84) and not(EX0-2<x<EX1+2 and EY0-2<y<EY1+2): b.lathe([(0,MZ-1.55),(.45,MZ-1.55)],8,"LightPanel",x,y)
ns=36                                                       # escalators: fixed walkable steps
for x0 in (EX0+.8,EX0+5.9):
    for k in range(ns): b.box(x0,-4+k*40/ns,0 if k<1 else (k-1)*MZ/ns,x0+4.2,-4+(k+1)*40/ns,(k+1)*MZ/ns,"DarkMetal","B")
for x in (EX0+.3,EX0+5.2,EX1-.5):
    b.poly([(x,-6,0),(x,36,0),(x,36,MZ+3),(x,-6,3)],"BrushedSteel"); b.poly([(x+.3,36,0),(x+.3,-6,0),(x+.3,-6,3),(x+.3,36,MZ+3)],"BrushedSteel"); b.poly([(x,-6,3),(x+.3,-6,3),(x+.3,36,MZ+3),(x,36,MZ+3)],"DarkMetal")
# below plaza level only the street side has windows; the other three sides are walls, with closed doors to the Concourse mall on the east
c7=L.T_CHAMFER
GAP=(-16.6,.6,13.4)                                      # opening to the Marriott corridor in the south wall of 1 WTC (ground plan S42); closed by a panel in 2 WTC
for x0,x1,z0,z1 in ((-W+c7,GAP[0],0,MZ-1.5),(GAP[1],W-c7,0,MZ-1.5),(GAP[0],GAP[1],GAP[2],MZ-1.5)): b.poly([(x1,-IN,z0),(x0,-IN,z0),(x0,-IN,z1),(x1,-IN,z1)],"Marble")
for p,q in (((IN,-W+c7),(IN,W-c7)),((W-c7,IN),(-W+c7,IN))): b.poly([(*q,0),(*p,0),(*p,MZ-1.5),(*q,MZ-1.5)],"Marble")
for k in range(17): b.box(IN-.5,-76+k*9,0,IN-.1,-69+k*9,8.5,"DarkMetal","B")
b.out("SM_Lobby"); place("SM_Lobby",*L.T1); place("SM_Lobby",*L.T2,0,90)
b=B(); b.box(GAP[0]-.1,-IN-.3,0,GAP[1]+.1,-IN,GAP[2]+.1,"Marble","SB"); b.out("SM_LobbyFill"); place("SM_LobbyFill",*L.T2,0,90)
b=B(); g0,g1,g2=GAP; yo=-W+GP                              # lining of the opening, sign and lit ceiling panel
for x,sg in ((g0,1),(g1,-1)): q=[(x,yo-3,0),(x,-IN,0),(x,-IN,g2),(x,yo-3,g2)]; b.poly(q if sg<0 else q[::-1],"LobbyMarble")
b.poly([(g0,yo-3,g2),(g0,-IN,g2),(g1,-IN,g2),(g1,yo-3,g2)][::-1],"HotelCeiling"); b.poly([(g0,yo-3,g2),(g0,-IN,g2),(g1,-IN,g2),(g1,yo-3,g2)],"HotelCeiling"); b.box(g0,yo-3,0,g1,-IN,.04,"HotelMarble","NESWB")
for x in (g0-.5,g1): b.box(x,-IN,0,x+.5,-IN+.25,g2+.5,"Brass","B")
b.box(g0-.5,-IN,g2,g1+.5,-IN+.25,g2+.5,"Brass",""); b.box(g0+1,-IN+.02,g2+.9,g1-1,-IN+.3,g2+5.4,"LobbyMarble","S")
b.out("SM_HotelLink"); place("SM_HotelLink",*L.T1)
# furniture, planters, ceiling and banners of the lobbies: lobby.py
# ---------- LOW BUILDINGS
def edges(p): P=ccw(p); return list(zip(P,P[1:]+P[:1]))
CUTS={k:json.load(open(f"{HRDY}/wtc{k}-v1/cuts.json")) for k in "456"}      # WTC Helper: rooms on the ground storey of 4, 5 and 6 WTC
HALLS=[(min(q[0] for q in e["hall_corners_ft"])-.5,min(q[1] for q in e["hall_corners_ft"])-.5,max(q[0] for q in e["hall_corners_ft"])+.5,max(q[1] for q in e["hall_corners_ft"])+.5) for c in CUTS.values() for e in c["escalators"]]
def pip(p,poly):                                            # is a point inside an outline
    c=False
    for a,d in zip(poly,list(poly[1:])+[poly[0]]):
        if (a[1]>p[1])!=(d[1]>p[1]) and p[0]<(d[0]-a[0])*(p[1]-a[1])/(d[1]-a[1])+a[0]: c=not c
    return c
def ground(b,q,mt):                                         # ground surface that leaves the escalator halls of 4, 5 and 6 WTC open
    hit=lambda v:any(max(p[0] for p in v)>h[0] and min(p[0] for p in v)<h[2] and max(p[1] for p in v)>h[1] and min(p[1] for p in v)<h[3] for h in HALLS)
    if not hit(q): b.poly(q,mt); return
    n=12; P=lambda i,j:tuple((q[0][k]*(1-i/n)+q[1][k]*i/n)*(1-j/n)+(q[3][k]*(1-i/n)+q[2][k]*i/n)*j/n for k in range(3))
    for i in range(n):
        for j in range(n):
            v=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]
            if not hit(v): b.poly(v,mt)
def cap_hole(b,poly,z,m,h,up=False):
    if len(h)==4 and not hasattr(h[0],"__len__"): h=[(h[0],h[1]),(h[0],h[3]),(h[2],h[3]),(h[2],h[1])]
    P=[Vector((x,y,0)) for x,y in ccw(poly)]; H=[Vector((x,y,0)) for x,y in ccw(h)[::-1]]; a=P+H
    for t in tessellate_polygon([P,H]):
        q=[(a[k].x,a[k].y) for k in t]; q=q if (cross(*q)>0)==up else q[::-1]; b.poly([(*c,z) for c in q],m)
def banded(name,poly,z0,ztop,fh,mu,glass,band,mull,frac=.42,ground=0,colm=None,depth=.7,parapet=4):
    b=B(); P=ccw(poly); zb=z0+ground; done=[]
    n=max(1,round((ztop-parapet-zb)/fh)); fh=(ztop-parapet-zb)/n; E_=edges(poly)
    def unit(e): l=math.dist(*e); return ((e[1][0]-e[0][0])/l,(e[1][1]-e[0][1])/l)
    for ei,(p,q) in enumerate(E_):
        ln=math.dist(p,q); ux,uy=unit((p,q)); nx,ny=uy,-ux
        def shift(e):                                       # how far the corner moves along this wall per foot of offset: every layer meets its neighbour in a mitre
            vx,vy=unit(e); mx_,my_=vy,-vx; k=1+nx*mx_+ny*my_; return ((nx+mx_)*ux+(ny+my_)*uy)/k
        k0,k1=shift(E_[ei-1]),shift(E_[(ei+1)%len(E_)]); at=lambda s,o,z:(p[0]+ux*s+nx*o,p[1]+uy*s+ny*o,z); S0=lambda o:k0*o; S1=lambda o:ln+k1*o
        quad=lambda o0,za,o1,zc,m_,uv=None:b.poly([at(S0(o0),o0,za),at(S1(o0),o0,za),at(S1(o1),o1,zc),at(S0(o1),o1,zc)],m_,None,uv)
        D=depth+.35; we=.6 if name in ("SM_WTC4","SM_WTC5","SM_WTC6") else .22 if name!="SM_WTC7" else .35; sa_=max(0,S0(D))+we; sb_=min(ln,S1(D))-we; k=max(1,round((sb_-sa_)/mu)); U=lambda s:(s-sa_)/(sb_-sa_)*k
        for i in range(n):
            b.col=rc(); a=zb+i*fh; c=a+fh*frac; t=a+fh; quad(depth,a,depth,c,band); quad(depth,c,0,c,band); quad(0,a,depth,a,band)
            if name!="SM_WTC7": [quad(.09,z_,.09,z_+.14,"DarkMetal") for z_ in (c,t-.14)]; quad(depth+.05,c-.16,depth+.05,c,mull); quad(depth+.05,c,depth,c,mull)      # slim frame of the glass and the lip of the sill
            b.col=(RP.random(),(ei*.37+.1)%1,RP.random()); quad(0,c,0,t,glass,((U(0),0),(U(ln),0),(U(ln),1),(U(0),1)))   # u counts panes between mullions, v runs sill to head
        quad(depth,ztop-parapet,depth,ztop,band)
        for i in range(k+1):
            s=sa_+(sb_-sa_)*i/k; w=.6 if name in ("SM_WTC4","SM_WTC5","SM_WTC6") and i%6==0 else we if i in(0,k) else .22 if name!="SM_WTC7" else .35
            s0,s1=s-w,s+w; cv0,cv1=i==0 and k0<-.01,i==k and k1>.01
            if cv0: s0=S0(D)
            if cv1: s1=S1(D)
            b.poly([at(s0,D,zb),at(s1,D,zb),at(s1,D,ztop),at(s0,D,ztop)],mull)
            if not cv0: b.poly([at(s0,0,zb),at(s0,D,zb),at(s0,D,ztop),at(s0,0,ztop)],mull)
            if not cv1: b.poly([at(s1,D,zb),at(s1,0,zb),at(s1,0,ztop),at(s1,D,ztop)],mull)
        if ground:                                          # recessed glazed ground floor behind columns
            rooms=name in ("SM_WTC4","SM_WTC5","SM_WTC6"); g0,g1=S0(-12),S1(-12); kk=max(1,round((g1-g0)/5))
            if not rooms: quad(-12,z0,-12,zb,"ShopGlass")
            for i in range(0 if rooms else kk+1):                           # shopfront frames (C)
                s=min(max(g0+(g1-g0)*i/kk,g0+.12),g1-.12); b.poly([at(s-.12,-11.8,z0),at(s+.12,-11.8,z0),at(s+.12,-11.8,zb),at(s-.12,-11.8,zb)],"BronzeMetal")
            for za,zc in () if rooms else ((z0,z0+.5),(z0+8.6,z0+8.95),(zb-1.2,zb)): quad(-11.85,za,-11.85,zc,"BronzeMetal")
            k=max(1,round(ln/30))
            for i in range(k+1):
                s=min(max(ln*i/k,1.5),ln-1.5); c=at(s,-1.5,0)
                if any(math.hypot(c[0]-q_[0],c[1]-q_[1])<4 for q_ in done): c=None
                if c: done.append(c); b.box(c[0]-1.1,c[1]-1.1,z0,c[0]+1.1,c[1]+1.1,zb,colm or mull,"TB")
                if i<k and name in ("SM_WTC4","SM_WTC5","SM_WTC6"):
                    sa,sb=ln*i/k,ln*(i+1)/k; zz=lambda u:zb-.4-4.6*abs(u)**3; K=16; cl=lambda s:min(max(s,S0(-11.9)),S1(-11.9)); c2=lambda s:min(max(s,S0(.2)),S1(.2))
                    for j in range(K):
                        u0,u1=2*j/K-1,2*(j+1)/K-1; q0,q1=sa+(sb-sa)*(u0+1)/2,sa+(sb-sa)*(u1+1)/2
                        b.poly([at(c2(q0),.2,zz(u0)),at(c2(q1),.2,zz(u1)),at(c2(q1),.2,zb+.3),at(c2(q0),.2,zb+.3)],mull)
                        if cl(q1)-cl(q0)>.01: b.poly([at(cl(q0),-11.9,zz(u0)),at(cl(q1),-11.9,zz(u1)),at(c2(q1),.2,zz(u1)),at(c2(q0),.2,zz(u0))],"Soffit")
    if ground:                                              # solid core and ceiling lights behind the shop glass (C)
        if name=="SM_WTC5": cap_hole(b,poly,zb,band,CUTS["5"]["borders_second_floor"]["hole_ft"])      # Borders has a second floor
        else: b.cap(poly,zb,band,False)
        def inset(o):
            r=[]
            for i in range(len(P)):
                a_,b_,c_=P[i-1],P[i],P[(i+1)%len(P)]; l1,l2=math.dist(a_,b_),math.dist(b_,c_); n1=(-(b_[1]-a_[1])/l1,(b_[0]-a_[0])/l1); n2=(-(c_[1]-b_[1])/l2,(c_[0]-b_[0])/l2); k=1+n1[0]*n2[0]+n1[1]*n2[1]
                r.append((b_[0]+o*(n1[0]+n2[0])/k,b_[1]+o*(n1[1]+n2[1])/k))
            return r
        if name in ("SM_WTC4","SM_WTC5","SM_WTC6"): inset=None
        else: b.wall(inset(30 if name!="SM_WTC3" else 24),z0,zb,"InteriorWall"); b.cap(inset(13),z0+.05,"LobbyFloor")
        for p,q in edges(inset(20)) if inset else ():
            ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln
            for i in range(int(ln//12)):
                s=6+i*12; x,y=p[0]+ux*s,p[1]+uy*s; b.box(x-1.5,y-1.5,zb-.3,x+1.5,y+1.5,zb-.1,"LightPanel","T")
    b.cap(poly,ztop-1,"RoofGravel")
    b.out(name); place(name)
for n,p in (("4",L.WTC4),("5",L.WTC5),("6",L.WTC6)): 
    banded("SM_WTC"+n,p,L.PLAZA,L.H["WTC"+n],13,4.2,"DarkGlass","BronzeMetal","BronzeMetal",.34,ground=18)
    b=B(); b.wall(p,0,L.PLAZA,"PlazaStone"); b.out(f"SM_WTC{n}_Podium"); place(f"SM_WTC{n}_Podium")
# WTC 3 (the hotel) is built in hotel.py, further down
banded("SM_WTC7",L.WTC7,0,L.H["WTC7"],12.8,9.5,"DarkGlass","RedGranite","RedGranite",.42,ground=44,colm="RedGranite",parapet=8)

# ---------- GROUND, PLAZA, STAIRS
b=B(); step=60
for i in range(-22,27):
    for j in range(-32,34):
        x,y=i*step,j*step; q=[(x,y),(x+step,y),(x+step,y+step),(x,y+step)]; ground(b,[(px,py,L.grade(px)-.5) for px,py in q],"Asphalt")
b.out("SM_Streets"); place("SM_Streets")
b=B()                                                       # lane markings (C: typical US widths, layout not surveyed)
def paint(p,q,w,dash=0,mt="PaintWhite"):
    ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln; s=0; stepl=dash or 20
    while s<ln:
        e=min(s+(10 if dash else stepl),ln); c=[(p[0]+ux*t-uy*o,p[1]+uy*t+ux*o) for t,o in((s,-w/2),(e,-w/2),(e,w/2),(s,w/2))]; b.poly([(x,y,L.grade(x)-.44) for x,y in c],mt); s+=stepl
we,wn=(-130,-320),(-410,435); du=((wn[0]-we[0])/math.dist(we,wn),(wn[1]-we[1])/math.dist(we,wn)); far=lambda o,t:(we[0]-du[1]*o+du[0]*t,we[1]+du[0]*o+du[1]*t)
for o in (14,26,38,100,112,124): paint(far(o,-700),far(o,1100),.5,40)
for o in (52,86): paint(far(o,-700),far(o,1100),.5,0,"PaintYellow")
ce,cn=(632,-325),(622,518); d2=((cn[0]-ce[0])/math.dist(ce,cn),(cn[1]-ce[1])/math.dist(ce,cn))
for o in (13,25,37): paint((ce[0]+d2[1]*o-d2[0]*500,ce[1]-d2[0]*o-d2[1]*500),(cn[0]+d2[1]*o+d2[0]*600,cn[1]-d2[0]*o+d2[1]*600),.5,40)
for y,x0,x1 in ((575,-90,560),(-352,-90,620)): paint((x0,y),(x1,y),.5,0,"PaintYellow")
def zebra(p,q,w=11):                                        # crosswalk from kerb p to kerb q: bars 2 ft wide every 4 ft
    ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln
    for i in range(int(ln//4)): s=2+i*4; c=[(p[0]+ux*t-uy*o,p[1]+uy*t+ux*o) for t,o in ((s,-w/2),(s+2,-w/2),(s+2,w/2),(s,w/2))]; b.poly([(x,y,L.grade(x)-.44) for x,y in c],"PaintWhite")
for t_ in (-165,640): zebra(far(2,t_),far(136,t_)); zebra((ce[0]+d2[1]*3+d2[0]*(t_+30),ce[1]-d2[0]*3+d2[1]*(t_+30)),(ce[0]+d2[1]*48+d2[0]*(t_+30),ce[1]-d2[0]*48+d2[1]*(t_+30)))
b.out("SM_RoadPaint",collide=False); place("SM_RoadPaint")
S=ccw(L.SITE)
b=B()                                                       # site sidewalk at street grade, following the slope in slices
cx=sum(p[0] for p in S)/len(S); cy=sum(p[1] for p in S)/len(S)
for p,q in edges(S):
    n=max(1,int(math.dist(p,q)//40))
    for i in range(n):
        u,v=[(p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n) for t in (i,i+1)]
        s=lambda w,k:(w[0]+(cx-w[0])*k,w[1]+(cy-w[1])*k); w0,w1=s(u,.16),s(v,.16)
        ground(b,[(*u,L.grade(u[0])),(*v,L.grade(v[0])),(*w1,L.grade(w1[0])),(*w0,L.grade(w0[0]))],"Sidewalk"); b.poly([(*u,L.grade(u[0])-.5),(*v,L.grade(v[0])-.5),(*v,L.grade(v[0])),(*u,L.grade(u[0]))],"Curb")
for o0,o1,t0,t1 in ((139,760,-60,1010),(61,77,-120,600),(61,77,690,1050)):      # paved ground of the World Financial Center and the raised strip in the middle of West Street (widths ESTIMATED)
    n=max(1,int((t1-t0)//60)); m=max(1,int((o1-o0)//60))
    for i in range(n):
        for j in range(m):
            q=[far(o0+(o1-o0)*a/m,t0+(t1-t0)*e/n) for a,e in ((j,i),(j,i+1),(j+1,i+1),(j+1,i))]; q=q if cross(*q[:3])>0 else q[::-1]; ground(b,[(x,y,L.grade(x)-.02) for x,y in q],"Sidewalk")
    for u_,v_ in ((far(o0,t0),far(o0,t1)),(far(o1,t0),far(o1,t1)),(far(o0,t0),far(o1,t0)),(far(o0,t1),far(o1,t1))):
        k_=max(1,int(math.dist(u_,v_)//60))
        for i in range(k_):
            a,e=[(u_[0]+(v_[0]-u_[0])*w_/k_,u_[1]+(v_[1]-u_[1])*w_/k_) for w_ in (i,i+1)]
            for w0,w1 in ((a,e),(e,a)): b.poly([(*w0,L.grade(w0[0])-.6),(*w1,L.grade(w1[0])-.6),(*w1,L.grade(w1[0])-.02),(*w0,L.grade(w0[0])-.02)],"Curb")
b.out("SM_SiteWalk"); place("SM_SiteWalk")
x5=max(p[0] for p in L.WTC5)
# Plaza deck outline: between the buildings, open to Church St on the east (C: exact deck edge)
# West face of 1 WTC and south face of 2 WTC stay open to street level, as in NCSTAR 1-1 Fig 2-2
_t=lambda c,x,y:(c[0]+x,c[1]+y); w=W-.3
_W0,_W1=L.WTC3[5],L.WTC3[4]; _hl=math.dist(_W0,_W1); _u=((_W1[0]-_W0[0])/_hl,(_W1[1]-_W0[1])/_hl); _h=lambda s,t:(_W0[0]+_u[0]*s-_u[1]*t,_W0[1]+_u[1]*s+_u[0]*t)
HEDGE=[(L.WTC3[0][0]-11,L.WTC3[0][1]+17),(L.WTC3[1][0],L.WTC3[1][1]+17),L.WTC3[1],L.WTC3[2],_h(59,63.3),_h(59,102),_h(112,102),_h(112,106),_h(142,106),_h(142,110),_h(239,110)]     # along the hotel: no parapet here
DECK=[(-232,505),(-228,276),_t(L.T1,-w+7,w),_t(L.T1,w-7,w),_t(L.T1,w,w-7),_t(L.T1,w,-w+7),_t(L.T1,w-7,-w),_t(L.T1,-w+7,-w),(-212,60),*HEDGE,
  _t(L.T2,-w,-w+7),_t(L.T2,-w,w-7),_t(L.T2,-w+7,w),_t(L.T2,w-7,w),_t(L.T2,w,w-7),_t(L.T2,w,-w+7),(226,-300),(560,-262),(552,505),(-150,535)]
b=B(); fx,fy=L.FOUNTAIN; ringp=lambda r,n=72:[(fx+r*math.cos(2*math.pi*i/n),fy+r*math.sin(2*math.pi*i/n)) for i in range(n)]; holes=[ringp(L.RING_OUT)]+[CUTS[k]["plaza_deck"]["ring"] for k in "456"]
def deck_with_holes(outer,hs):
    P=[Vector((x,y,0)) for x,y in ccw(outer)]; H_=[[Vector((x,y,0)) for x,y in ccw(h)[::-1]] for h in hs]; allp=P+[v for h in H_ for v in h]
    for t in tessellate_polygon([P]+H_):
        q=[(allp[k].x,allp[k].y) for k in t]; q=q if cross(*q)>0 else q[::-1]; b.poly([(*c,L.PLAZA) for c in q],"PlazaPaving")
deck_with_holes(DECK,holes)
STAIRS=[]                                                   # (edge index fraction) gaps in the parapet where stairs land
def stair(cx,cy,dirx,diry,w,ztop,zbot):
    n=max(1,math.ceil((ztop-zbot)/.5)); r=(ztop-zbot)/n; t=1.0; px,py=-diry,dirx
    for i in range(n):
        z=ztop-r*(i+1); o=i*t; c=[(cx+dirx*o+px*s*w/2,cy+diry*o+py*s*w/2) for s in(1,-1)]; d=[(cx+dirx*(o+t)+px*s*w/2,cy+diry*(o+t)+py*s*w/2) for s in(-1,1)]
        b.prism(c+d,zbot-2,z,"PlazaStone"); 
    for s in (1,-1):
        e=(cx+px*s*(w/2+.6),cy+py*s*(w/2+.6)); L_=n*t
        for k in range(n):
            o=k*t; z=ztop-r*(k+1); q=[(e[0]+dirx*o+px*u*.6,e[1]+diry*o+py*u*.6) for u in(1,-1)]+[(e[0]+dirx*(o+t)+px*u*.6,e[1]+diry*(o+t)+py*u*.6) for u in(-1,1)]; b.prism(q,zbot-2,z+3,"PlazaStone")
    STAIRS.append((cx,cy,w))
stair(556.5,100,1,0,150,L.PLAZA,L.grade(585)); stair(50,518,0,1,44,L.PLAZA,L.grade(50)); stair(400,-281,0,-1,40,L.PLAZA,L.grade(400))
for p,q in edges(DECK):
    if all(any(math.dist(e,h)<.01 for h in HEDGE) for e in (p,q)): continue   # deck meets hotel
    if all(any(max(abs(e[0]-c[0]),abs(e[1]-c[1]))<W+.5 for c in (L.T1,L.T2)) for e in (p,q)): continue   # deck meets tower
    ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln; b.poly([(*p,-1),(*q,-1),(*q,L.PLAZA),(*p,L.PLAZA)],"PlazaStone")
    k=int(ln//5)
    for i in range(k):
        s0,s1=ln*i/k,ln*(i+1)/k; mx,my=p[0]+ux*(s0+s1)/2,p[1]+uy*(s0+s1)/2
        if any(math.hypot(mx-c[0],my-c[1])<c[2]/2+4 for c in STAIRS) or any(pip((mx,my),q_) for q_ in (L.WTC4,L.WTC5,L.WTC6)): continue
        A=(p[0]+ux*s0,p[1]+uy*s0); C=(p[0]+ux*s1,p[1]+uy*s1); o=(-uy*1.2,ux*1.2); b.prism([A,C,(C[0]+o[0],C[1]+o[1]),(A[0]+o[0],A[1]+o[1])],L.PLAZA,L.PLAZA+3.5,"PlazaStone")
for k_,q_ in (("4",L.WTC4),("5",L.WTC5),("6",L.WTC6)):        # floor of the arcades where they reach beyond the deck, with an edge wall
    cap_hole(b,q_,L.PLAZA-.05,"PlazaPaving",CUTS[k_]["plaza_deck"]["ring"],True)
    for p,q in edges(ccw(q_)):
        ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln; k=max(1,int(ln//5))
        for i in range(k):
            s0,s1=ln*i/k,ln*(i+1)/k; mx,my=p[0]+ux*(s0+s1)/2,p[1]+uy*(s0+s1)/2
            if pip((mx+uy*2.5,my-ux*2.5),DECK) or any(math.hypot(mx-c[0],my-c[1])<c[2]/2+4 for c in STAIRS): continue
            A=(p[0]+ux*s0,p[1]+uy*s0); C=(p[0]+ux*s1,p[1]+uy*s1); o=(-uy*1.2,ux*1.2); b.prism([A,C,(C[0]+o[0],C[1]+o[1]),(A[0]+o[0],A[1]+o[1])],L.PLAZA-.05,L.PLAZA+3.5,"PlazaStone")
b.out("SM_Plaza"); place("SM_Plaza")
# Sunken ring, basin, planters, steps, benches, lamps: geometry from L.* (rectified 1976 photo + aerial). The two smaller sculptures are ORIGINAL stand-ins; the sphere is a study likeness (sphere.py)
P0=L.PLAZA; ZL=-L.RING_DROP; R0,RI,RO=L.FOUNTAIN_R,L.RING_IN,L.RING_OUT; seg=360/L.SEG_N; gh=math.degrees(L.GAP_W/2/RO)
def pol(r,a): return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def sector(b,r0,r1,z0,z1,a0,a1,mt,n=1,inner=None):          # annular sector ramp/tread between two radii
    for i in range(n):
        u,v=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; b.poly([(*pol(r0,u),z0),(*pol(r1,u),z1),(*pol(r1,v),z1),(*pol(r0,v),z0)] if r1!=r0 else [(*pol(r0,u),z0),(*pol(r0,v),z0),(*pol(r0,v),z1),(*pol(r0,u),z1)],mt)
b=B(); sector(b,R0,RO,ZL,ZL,0,360,"RingPaving",144)
for k in range(L.SEG_N):                                    # three 6 in steps in each gap
    c=L.SEG_A0+seg*(k+.5)
    for i in range(3):
        r1=RO+.02-i*1.25; r0=r1-1.25; z=ZL+L.RING_DROP-(i)*.5
        if i: sector(b,r0,r1,z,z,c-gh,c+gh,"PlazaStone",4)
        for u,v in [(c-gh+2*gh*j/4,c-gh+2*gh*(j+1)/4) for j in range(4)]: b.poly([(*pol(r1 if not i else r1,v),z-.5),(*pol(r1,u),z-.5),(*pol(r1,u),z),(*pol(r1,v),z)][::-1],"PlazaStone")
b.out("SM_FountainRing"); place("SM_FountainRing",fx,fy,P0)
b=B(); ZT=1.15                                              # basin: polished dark granite, water flows to the rim and over it
b.lathe([(R0+.9,ZL),(R0+.9,ZL+.12),(R0,ZL+.12)],144,"DarkGranite"); b.lathe([(R0-.15,ZL),(R0,ZT-.35),(R0,ZT-.08),(R0-.12,ZT)],144,"DarkGranite"); b.lathe([(R0-.12,ZT),(R0-1.6,ZT)],144,"DarkGranite")
b.out("SM_Fountain",True); place("SM_Fountain",fx,fy,P0)
b=B(); b.lathe([(R0-.4,ZT+.03),(30,ZT+.06),(24,ZT+.16),(21,ZT+.55),(18,ZT+1.35),(15,ZT+2.05),(12.5,ZT+2.3),(9.5,ZT+2.2)],144,"Water"); b.out("SM_FountainWater",True,False); place("SM_FountainWater",fx,fy,P0)
exec(compile(open(os.path.join(R,"blender","sphere.py"),encoding="utf-8").read(),"sphere.py","exec"))
# planter segments with battered granite sides and a seat on the fountain side
b=B()
for k in range(L.SEG_N):
    c=L.SEG_A0+seg*k; h=seg/2-gh; n=14; top=2.0
    for r0,z0,r1,z1 in ((RO+.35,0,RO-.1,top),(RO-.1,top,RO-.6,top),(RO-.6,top,RO-.6,top-.35),(RI+.6,top-.35,RI+.6,top),(RI+.6,top,RI,top),(RI,top,RI-.25,ZL)): 
        for i in range(n):
            u,v=c-h+2*h*i/n,c-h+2*h*(i+1)/n; b.col=(.5,.5,.5); b.poly([(*pol(r0,u),z0),(*pol(r0,v),z0),(*pol(r1,v),z1),(*pol(r1,u),z1)],"PlanterStone")
    sector(b,RI+.6,RO-.6,top-.35,top-.35,c-h,c+h,"Soil",n)
    for a,s_ in ((c-h,1),(c+h,-1)): q=[(*pol(RI-.25,a),ZL),(*pol(RO+.35,a),ZL),(*pol(RO+.35,a),0),(*pol(RO-.1,a),top),(*pol(RI,a),top)]; b.poly(q if s_>0 else q[::-1],"PlanterStone")
    hs=h-1.2                                                # bench
    for i in range(n):
        u,v=c-hs+2*hs*i/n,c-hs+2*hs*(i+1)/n; q=lambda r,z:[(*pol(r,u),z),(*pol(r,v),z)]
        b.poly(q(RI-2.3,ZL+1.25)+q(RI-.2,ZL+1.25)[::-1],"PlanterStone",); b.poly((q(RI-2.3,ZL+1.5)+q(RI-.2,ZL+1.5)[::-1])[::-1],"PlanterStone"); b.poly(q(RI-2.3,ZL+1.25)[::-1]+q(RI-2.3,ZL+1.5),"PlanterStone")
    for a in (c-hs*.85,c-hs*.3,c+hs*.3,c+hs*.85): q=[pol(RI-2,a-.5),pol(RI-.2,a-.5),pol(RI-.2,a+.5),pol(RI-2,a+.5)]; b.wall(q,ZL,ZL+1.25,"PlanterStone")
b.out("SM_RingPlanters"); place("SM_RingPlanters",fx,fy,P0)
# flowers: low leaf cards with blossom cards above
def flowers(name,inside,area,cols,seed_,hmax=.55):
    R_=random.Random(seed_); b=B(); n=int(area*13)
    def card(x,y,z,s,mt,flat):
        a=R_.uniform(0,6.283); t=R_.uniform(.1,.7) if flat else R_.uniform(.5,1.2); u=Vector((math.cos(a),math.sin(a),0)); w=Vector((-math.sin(a)*math.cos(t),math.cos(a)*math.cos(t),math.sin(t))); c=Vector((x,y,z)); b.poly([c-u*s-w*s,c+u*s-w*s,c+u*s+w*s,c-u*s+w*s],mt,(0.,0.,1.)); 
    while n>0:
        x,y=inside(R_); n-=1; g=R_.uniform(.35,.7); b.col=(g*.32,g*.5,g*.16); card(x,y,R_.uniform(.05,hmax*.7),R_.uniform(.14,.26),"PlantLeaf",False)
        if R_.random()<.62: q=R_.choice(cols); g=R_.uniform(.7,1.15); b.col=tuple(min(1,v*g) for v in q); card(x,y,R_.uniform(hmax*.65,hmax),R_.uniform(.08,.13),"Blossom",True)
    # planar UVs per card: rewritten below
    me=b.out(name,collide=False,maxd=9000).data; uv=me.uv_layers["UV"].data
    for p in me.polygons:
        for li,(U,V) in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv[li].uv=(U,V)
VIOLET=[(.17,.05,.42),(.25,.07,.52),(.12,.04,.33),(.33,.12,.6)]; WARM=[(.85,.5,.03),(.8,.2,.03),(.7,.05,.03),(.9,.65,.05)]
def in_seg(R_): return pol(math.sqrt(R_.uniform((RI+.7)**2,(RO-.7)**2)),R_.uniform(-1,1)*(seg/2-gh-.6)/3)   # one third of a planter
flowers("SM_FlowersSeg",in_seg,36,VIOLET,1)
for k in range(L.SEG_N):
    for j in (-1,0,1): place("SM_FlowersSeg",fx,fy,P0+1.65,L.SEG_A0+seg*k+j*(seg/2-gh)*2/3)
flowers("SM_FlowersTub",lambda R_:pol(2.6*math.sqrt(R_.random()),R_.uniform(0,360)),21,WARM,2)
b=B(); b.lathe([(L.TUB_R-.15,0),(L.TUB_R,.15),(L.TUB_R,1.75),(L.TUB_R-.06,1.8),(L.TUB_R-.32,1.8),(L.TUB_R-.32,1.4)],48,"PlanterStone"); b.lathe([(L.TUB_R-.32,1.45),(0,1.45)],24,"Soil"); b.out("SM_Tub",True)
# lamp: slim pole, three-part cylindrical head in woven bronze-coloured shade (photos S9, S10)
b=B(); HP=L.LAMP_H-8.2; b.lathe([(.75,0),(.75,.12),(.45,.2),(.36,.9),(.3,1)],20,"BronzePole"); b.lathe([(.3,1),(.24,HP-.4)],20,"BronzePole"); b.lathe([(.24,HP-.4),(.5,HP-.1),(1.2,HP)],24,"BronzePole")
for i in range(3): z=HP+i*2.73; b.lathe([(1.2,z),(1.2,z+.14)],32,"BronzePole"); b.lathe([(1.14,z+.14),(1.14,z+2.6)],32,"LampShade"); b.lathe([(1.2,z+2.6),(1.2,z+2.73)],32,"BronzePole")
b.lathe([(1.2,L.LAMP_H-.01),(.9,L.LAMP_H+.15),(0,L.LAMP_H+.2)],32,"BronzePole"); b.out("SM_PlazaLamp",True)
b=B(); b.lathe([(.95,0),(.95,3),(.88,3.05),(.7,3.05),(.7,2.7)],28,"BrushedSteel"); b.lathe([(.7,2.8),(0,2.8)],20,"Joint"); b.out("SM_Bin",True)
b=B()                                                       # red granite bench (photo S9)
for sx in (-1,1): b.box(sx*2.7,-.85,0,sx*3.5,.85,1.12,"RedGranite")
b.box(-4,-1,1.12,4,1,1.52,"RedGranite"); b.out("SM_Bench")
for k in range(L.SEG_N):
    a=L.SEG_A0+seg*k; q=pol(L.LAMP_R,a); place("SM_PlazaLamp",fx+q[0],fy+q[1],P0,a); LT.append(dict(k="lamp",p=(fx+q[0],fy+q[1],P0+L.LAMP_H-4)))
    for r_,da in L.TUBS: q=pol(r_,a+da); place("SM_Tub",fx+q[0],fy+q[1],P0); place("SM_FlowersTub",fx+q[0],fy+q[1],P0+1.45,a*3+da*20)
    q=pol(L.LAMP_R+1,a+3); place("SM_Bin",fx+q[0],fy+q[1],P0)
    for da in (9,-13): q=pol(83 if da>0 else 85,a+da*1.35); place("SM_Bench",fx+q[0],fy+q[1],P0,a+da*1.35+90)   # C: bench positions
b=B()                                                       # original abstract: three leaning, faceted granite masses (not a copy of the 1970s artwork)
for lo,hi,z in (([(-13,-5),(-1,-7.5),(1.5,5),(-9,7.5)],[(-6.5,-1.6),(-2.6,-2.4),(-1.8,1.2),(-5.4,2)],13.5),([(2.6,-6.5),(12.5,-4),(11.5,5.5),(4.4,6)],[(6.4,-1.5),(8.6,-.9),(8.2,1.6),(6.6,1.8)],9.5),([(-1.5,7),(4,7.2),(3,11),(-2.4,10.4)],[(.2,8.2),(1.7,8.2),(1.4,9.4),(0,9.3)],4.2)):
    for i in range(4): j=(i+1)%4; b.poly([(*lo[i],0),(*lo[j],0),(*hi[j],z)],"DarkGranite"); b.poly([(*lo[i],0),(*hi[j],z),(*hi[i],z)],"DarkGranite")
    b.poly([(*q,z) for q in hi],"DarkGranite")
b.out("SM_StandIn_Block"); place("SM_StandIn_Block",*L.GRANITE,P0)
b=B()                                                          # own abstract steel piece: leaning square beams that cross and rest on each other, on a low plinth. A stand-in, not a copy of the real sculpture
def beam(p,q,w,tw):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.cross(Vector((0,0,1))).normalized(); v=u.cross(d); c_,s_=math.cos(math.radians(tw)),math.sin(math.radians(tw)); u,v=u*c_+v*s_,v*c_-u*s_; e=.07*w; O=[(-1,-1+2*.07),(-1+2*.07,-1),(1-2*.07,-1),(1,-1+2*.07),(1,1-2*.07),(1-2*.07,1),(-1+2*.07,1),(-1,1-2*.07)]; R0=[u*x*w/2+v*y*w/2 for x,y in O]
    for k in range(8): b.poly([tuple(p+R0[k]),tuple(q+R0[k]),tuple(q+R0[(k+1)%8]),tuple(p+R0[(k+1)%8])],"BrushedSteel")
    b.poly([tuple(q+r_) for r_ in R0[::-1]],"BrushedSteel"); b.poly([tuple(p+r_) for r_ in R0],"BrushedSteel")
beam((-5.5,-1,.6),(3.2,1.5,17),2.6,12); beam((5.8,1.6,.6),(-3.4,-.6,21),2.4,30); beam((-1.4,5,.6),(1.2,-3.6,15.5),2.2,8); beam((-7,-.4,12.2),(6.8,1.8,19.5),2.0,20); beam((-2,3.2,20),(2.6,-2.8,25),1.8,40)
b.lathe([(9,0),(9,.55),(8.85,.62),(0,.62)],48,"DarkGranite"); b.out("SM_StandIn_Mast"); place("SM_StandIn_Mast",*L.STEEL,P0)
b=B(); b.lathe([(6,0),(6,1.5),(5.4,1.5),(5.4,1.2),(0,1.2)],64,"DarkGranite"); b.out("SM_MemorialFountain",True); place("SM_MemorialFountain",*L.MEMORIAL,P0)
b=B(); b.lathe([(6.5,0),(7,2.2),(6.2,2.2),(6.2,1.8),(0,1.8)],48,"PlanterStone"); b.out("SM_Planter",True)
b=B(); b.lathe([(1.5,0),(1.9,2),(1.6,2),(1.6,1.7),(0,1.7)],32,"PlanterStone"); b.out("SM_PlanterSmall",True)
# entrance pylons (photo S9: pale slab with dark lettered panel, one near each entrance; size C)
def text(b,s_,x,y,z,size,mt):
    cu=bpy.data.curves.new("t","FONT"); cu.body=s_; cu.size=size; cu.align_x="CENTER"; o=bpy.data.objects.new("t",cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for p in me.polygons: q=[me.vertices[i].co for i in p.vertices]; b.poly([(x+v.x,y,z+v.y) for v in q],mt); b.poly([(x-v.x,-y,z+v.y) for v in q],mt)
    bpy.data.objects.remove(o)
for n_,w1 in (("1","One"),("2","Two")):
    b=B(); b.box(-1.6,-.45,0,1.6,.45,9,"PylonWhite","B"); b.box(-1.45,-.5,4.6,1.45,.5,8.4,"PylonDark"); text(b,n_,0,-.52,7.1,1.3,"PylonRed")
    for i,t in enumerate((w1+" World","Trade Center")): text(b,t,0,-.52,6.4-i*.42,.36,"PylonWhite")
    b.out("SM_Pylon"+n_)
place("SM_Pylon1",L.T1[0]+W+16,L.T1[1]-24,P0,90); place("SM_Pylon2",L.T2[0]+24,L.T2[1]+W+16,P0,180); place("SM_Pylon2",L.T2[0]-24,L.T2[1]-W-18,0,0)
# trees: recursive branches, sprig cards at the tips, crown normals for soft shading
def tree(name,H_,spread,stems,seed_,leafn):
    R_=random.Random(seed_); b=B(); tips=[]
    def limb(p,d,ln,r,lv):
        n=3 if lv else 5; q=p; dr=d.copy()
        for i in range(n):
            nd=(dr+Vector((R_.gauss(0,.13),R_.gauss(0,.13),R_.gauss(.05,.06)))).normalized(); e=q+nd*ln/n; r0,r1=r*(1-.5*i/n),r*(1-.5*(i+1)/n); u=nd.orthogonal().normalized(); w=nd.cross(u); K=8 if lv==0 else 5 if lv==1 else 3
            for k in range(K):
                a0,a1=2*math.pi*k/K,2*math.pi*(k+1)/K; o=lambda a:u*math.cos(a)+w*math.sin(a); b.poly([q+o(a0)*r0,q+o(a1)*r0,e+o(a1)*r1,e+o(a0)*r1],"Bark")
            q=e; dr=nd
            if lv<3 and (i>=1 or lv):
                for _ in range(3 if lv==0 else 2):
                    a=R_.uniform(0,6.283); t=R_.uniform(.55,1.0); sd=(nd*math.cos(t)+(u*math.cos(a)+w*math.sin(a))*math.sin(t)*spread); limb(q,sd.normalized(),ln*R_.uniform(.42,.62),r1*.55,lv+1)
            if lv>=2: tips.append(q)
        tips.append(q)
    for k in range(stems): a=6.283*k/max(stems,1); limb(Vector((.35*math.cos(a),.35*math.sin(a),0))*(stems>1),Vector((.22*math.cos(a)*(stems>1),.22*math.sin(a)*(stems>1),1)).normalized(),H_*.62,H_*.013/(1+.35*(stems>1)),0)
    c=sum(tips,Vector())/len(tips); nb=len(b.f)
    for _ in range(leafn):
        t=R_.choice(tips); p=t+Vector([R_.gauss(0,.55) for _ in range(3)]); u=Vector([R_.gauss(0,1) for _ in range(3)]).normalized(); w=u.orthogonal().normalized(); k=R_.uniform(.45,.75); g=R_.uniform(.75,1.2); b.col=(.5*g*R_.uniform(.8,1.1),.5*g,.5*g*R_.uniform(.7,1)); n_=((p-c).normalized()*.8+Vector((0,0,.5))).normalized(); b.poly([p-u*k-w*k,p+u*k-w*k,p+u*k+w*k,p-u*k+w*k],"Leaves",tuple(n_))
    me=b.out(name,collide=False).data; uv=me.uv_layers["UV"].data; mi=b.names.index("Leaves")
    for q in me.polygons:
        if q.material_index==mi and len(q.loop_indices)==4:
            for li,(U,V) in zip(q.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv[li].uv=(U,V)
tree("SM_Tree0",30,1.0,1,1,2600); tree("SM_Tree1",32,.95,1,2,2800); tree("SM_Tree2",27,1.1,1,3,2400); tree("SM_Birch",18,.75,3,4,1100)
for i,(x,y) in enumerate(L.PLANTERS): place("SM_Planter",x,y,P0); place(f"SM_Tree{i%3}",x,y,P0+1.5,i*47,.66)
for i,(x,y) in enumerate(L.TREES): place(f"SM_Tree{i%3}",x,y,P0 if x<560 and y>-300 and y<515 else L.grade(x),i*77,.9)
for k in range(0,L.SEG_N,2): q=pol((RI+RO)/2,L.SEG_A0+seg*k+6); place("SM_Birch",fx+q[0],fy+q[1],P0+1.6,k*50)          # photo S9 shows young birches in the ring planters (count C)
b=B()                                                       # planted beds beside 2 WTC and 6 WTC (B: aerial)
def bed(p,q):
    x0,x1=sorted((p[0],q[0])); y0,y1=sorted((p[1],q[1])); b.box(x0,y0,P0,x1,y1,P0+1.4,"PlanterStone","BT")
    for u in ((x0,y0,x1,y0+.8),(x0,y1-.8,x1,y1),(x0,y0,x0+.8,y1),(x1-.8,y0,x1,y1)): b.box(u[0],u[1],P0+1.0,u[2],u[3],P0+1.4,"PlanterStone","B")
    b.cap([(x0+.8,y0+.8),(x1-.8,y0+.8),(x1-.8,y1-.8),(x0+.8,y1-.8)],P0+1.15,"Soil"); RB=random.Random(9)
    for _ in range(int((x1-x0)*(y1-y0)*1.1)):
        c=Vector((RB.uniform(x0+1,x1-1),RB.uniform(y0+1,y1-1),P0+RB.uniform(1.3,3.0))); u=Vector([RB.gauss(0,1) for _ in range(3)]).normalized(); w=u.orthogonal().normalized(); k=RB.uniform(.4,.65); g=RB.uniform(.6,1); b.col=(.4*g,.45*g,.35*g); b.poly([c-u*k-w*k,c+u*k-w*k,c+u*k+w*k,c-u*k+w*k],"Leaves",(0,0,1))
bed(L.a(1006,822),L.a(1108,902)); bed(L.a(640,302),L.a(800,350)); ob=b.out("SM_Beds"); uv=ob.data.uv_layers["UV"].data; mi=b.names.index("Leaves"); place("SM_Beds")
for q in ob.data.polygons:
    if q.material_index==mi:
        for li,(U,V) in zip(q.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv[li].uv=(U,V)
# ---------- plaza life (v0.4): original designs after the kinds of object in photos S9 and S10; positions C
STRIPES=("FabricRed","FabricWhite","FabricBlue","FabricWhite")
def two(b,p,mt): b.poly(p,mt); b.poly(p[::-1],mt)
def parasol(b,r,z0,rise,n=12,val=.55,cx=0,cy=0,pole=.09):
    for i in range(n):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; m_=STRIPES[i%4]; q=lambda k,a,z:(cx+r*k*math.cos(a),cy+r*k*math.sin(a),z); K=3
        for j in range(K): k0,k1=1-j/K,1-(j+1)/K; h=lambda k:z0+rise*(1-k)**.85; two(b,[q(k0,a0,h(k0)),q(k0,a1,h(k0)),q(k1,a1,h(k1)),q(k1,a0,h(k1))] if j<K-1 else [q(k0,a0,h(k0)),q(k0,a1,h(k0)),(cx,cy,h(0))],m_)
        am=(a0+a1)/2; two(b,[q(1,a0,z0-val*.7),q(1,am,z0-val),q(1,a1,z0-val*.7),q(1,a1,z0),q(1,a0,z0)],m_); e=q(1,a0,z0-.04); 
    b.lathe([(pole,0),(pole,z0+rise+.25),(0,z0+rise+.3)],10,"BrushedSteel",cx,cy)
def chair(b,cx,cy,yaw):
    c_,s_=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); T_=lambda x,y,z:(cx+x*c_-y*s_,cy+x*s_+y*c_,z)
    def bx(x0,y0,z0,x1,y1,z1,mt):
        v=[T_(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        for f_ in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)): b.poly([v[i] for i in f_],mt)
    bx(-.68,-.68,1.44,.68,.68,1.5,"ChairGreen")
    for x in(-.64,.6): 
        for y in(-.64,.6): bx(x,y,0,x+.05,y+.05,1.44,"ChairGreen")
    for x in(-.66,.61): bx(x-.0,-.7,1.5,x+.05,-.64,2.75,"ChairGreen")
    for z in(1.95,2.25,2.55): bx(-.66,-.69,z,.66,-.65,z+.16,"ChairGreen")
b=B(); b.lathe([(1.25,2.32),(1.3,2.36),(1.3,2.42),(0,2.42)],28,"PylonWhite"); b.lathe([(0,2.32),(1.25,2.32)],28,"DarkMetal"); b.lathe([(.9,0),(.9,.12),(.12,.2)],20,"DarkMetal"); parasol(b,4.3,7.0,1.5)
for i in range(4): a=math.radians(45+90*i); chair(b,2.35*math.cos(a),2.35*math.sin(a),45+90*i+90)          # the seat faces the table
b.out("SM_CafeSet",maxd=16000)
b=B(); parasol(b,9.5,8.2,3.4,16,.9,pole=.16)
for i in range(10):                                         # round counter with a gap at the back
    a0,a1=[math.radians(-150+300*(i+t)/10) for t in(0,1)]; q=lambda r,a:(r*math.cos(a),r*math.sin(a)); O=[q(5.6,a0),q(5.6,a1),q(4.4,a1),q(4.4,a0)]
    b.prism(O,0,3.2,"PylonWhite"); b.prism([q(5.9,a0),q(5.9,a1),q(4.3,a1),q(4.3,a0)],3.2,3.35,"BrushedSteel")
    b.wall([q(5.63,a0),q(5.63,a1),q(5.5,a1),q(5.5,a0)],1.2,2.1,"FabricRed" if i%2 else "FabricBlue")
for a,h_,m_ in((-60,.9,"FabricRed"),(-20,1.3,"BrushedSteel"),(25,.8,"SignalYellow"),(70,1.1,"BrushedSteel")): x,y=5*math.cos(math.radians(a)),5*math.sin(math.radians(a)); b.box(x-.5,y-.5,3.35,x+.5,y+.5,3.35+h_,m_,"B")
b.out("SM_Stall")
b=B(); b.box(-3.2,-1.3,1.0,3.2,1.3,3.4,"BrushedSteel"); b.box(-3.4,-1.5,3.4,3.4,1.5,3.5,"BrushedSteel"); b.box(-3.0,-.9,3.5,.4,1.1,4.3,"BrushedSteel","B"); b.box(.8,-.9,3.5,2.8,.9,4.0,"DarkMetal","B"); b.box(3.2,-1.2,2.5,4.2,1.2,2.6,"BrushedSteel")
for x,m_ in((-2.6,"FabricRed"),(-1.0,"SignalYellow"),(.6,"FabricBlue"),(2.0,"FabricRed")): b.poly([(x-.55,-1.33,1.3),(x+.75,-1.33,1.3),(x+.75,-1.33,3.0),(x-.55,-1.33,3.0)],"PylonWhite"); b.poly([(x-.45,-1.35,2.2),(x+.65,-1.35,2.2),(x+.65,-1.35,2.9),(x-.45,-1.35,2.9)],m_)
for x in(-2,2):
    for y in(-1.4,1.4):
        P_=[(x+.95*math.cos(t*math.pi/10),y,.95+.95*math.sin(t*math.pi/10)) for t in range(20)]; two(b,P_,"DarkMetal"); P_=[(x+.6*math.cos(t*math.pi/10),y*1.03,.95+.6*math.sin(t*math.pi/10)) for t in range(20)]; two(b,P_,"BrushedSteel")
text(b,"HOT DOGS   PRETZELS   SODA",0,-1.53,3.05,.34,"PylonRed"); parasol(b,4.4,7.2,1.5,12,.6,1.8,0); b.out("SM_Cart",maxd=16000)
b=B(); b.lathe([(.5,0),(.5,.3),(.26,.4),(.16,38)],16,"PylonWhite"); b.lathe([(0,38.7),(.35,38.35),(0,38)][::-1],14,"StandInBronze"); FW,FH=11.,5.8; wave=lambda u:.55*math.sin(u*5.2+.4)*u**.6; sag=lambda u:-1.1*u*u
NU=22
for i in range(NU):
    u0,u1=i/NU,(i+1)/NU
    for j in range(13):
        v0,v1=j/13,(j+1)/13; canton=j>=6 and u0<.4; m_="FabricBlue" if canton else "FabricRed" if j%2==0 else "FabricWhite"; two(b,[(.2+FW*u0*.94,wave(u0),32+FH*v0+sag(u0)),(.2+FW*u1*.94,wave(u1),32+FH*v0+sag(u1)),(.2+FW*u1*.94,wave(u1),32+FH*v1+sag(u1)),(.2+FW*u0*.94,wave(u0),32+FH*v1+sag(u0))],m_)
for r_ in range(9):                                         # fifty stars
    for c_ in range(6 if r_%2==0 else 5):
        u=(.033+.066*c_+(.033 if r_%2 else 0))*.97; v=6/13+(r_+.7)*(7/13)/9.4; x,z_,y=.2+FW*u*.94,32+FH*v+sag(u),wave(u)
        for off in(-.03,.03): st5=[(x+(.13 if t%2==0 else .055)*math.sin(t*math.pi/5),y+off,z_+(.13 if t%2==0 else .055)*math.cos(t*math.pi/5)) for t in range(10)]; [b.poly([(x,y+off,z_),st5[t],st5[(t+1)%10]][::(1 if off>0 else -1)],"FabricWhite") for t in range(10)]
b.out("SM_FlagPole",collide=False)
def horn(b,z,tilt=.35):                                     # weatherproof two-way box on a bracket
    for sg in(-1,1):
        f=lambda x,y,zz:(sg*(.35+x),y,z+zz-tilt*x*.6); v=[f(x,y,zz) for zz in(0,1.7) for x,y in((0,-.5),(.85,-.62),(.85,.62),(0,.5))]
        for f_ in((0,1,5,4),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)): b.poly([v[i] for i in f_][::sg],"DarkMetal")
        b.poly([v[i] for i in(1,2,6,5)][::sg],"SpeakerGrille")
b=B(); horn(b,0); b.box(-.4,-.12,.6,.4,.12,.85,"DarkMetal"); b.out("SM_SpeakerPair",collide=False)
b=B(); b.lathe([(.7,0),(.7,.12),(.2,.25),(.16,11.6),(0,11.7)],14,"BronzePole"); horn(b,9.6); b.box(-.4,-.12,10.2,.4,.12,10.45,"DarkMetal"); b.out("SM_SpeakerPost")
# clipped shrub for the round planters
b=B(); RB=random.Random(31)
for _ in range(620):
    d=Vector([RB.gauss(0,1) for _ in range(3)]).normalized(); d.z=abs(d.z); r=2.15*RB.uniform(.72,1)*(1+.12*math.sin(5*math.atan2(d.y,d.x))); c=Vector((d.x*r,d.y*r,d.z*r*.85)); u=Vector([RB.gauss(0,1) for _ in range(3)]).normalized(); w=u.orthogonal().normalized(); k=RB.uniform(.2,.36); g=RB.uniform(.55,1.1)*(.55+.45*d.z); b.col=(.55*g,.52*g,.28*g); b.poly([c-u*k-w*k,c+u*k-w*k,c+u*k+w*k,c-u*k+w*k],"Leaves",tuple(d))
me=b.out("SM_Shrub",collide=False,maxd=20000).data; uv=me.uv_layers["UV"].data
for q in me.polygons:
    for li,(U,V) in zip(q.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv[li].uv=(U,V)
# pigeons
b=B(); el=lambda cx,cz,rx,rz,n,m_,k=8:b.lathe([(rx*math.sin(math.pi*t/n),cz-rz*math.cos(math.pi*t/n)) for t in range(n+1)],k,m_,cx,0); b.col=(.5,.5,.5)
el(0,.34,.17,.15,6,"PigeonGrey",10); el(.2,.58,.085,.09,5,"PigeonDark"); 
for sy in(-1,1): two(b,[(-.1,sy*.15,.42),(.12,sy*.14,.4),(-.3,sy*.06,.28)],"PigeonDark"); b.box(.02,sy*.06-.008,0,.036,sy*.06+.008,.22,"FabricRed","TB")
two(b,[(-.1,-.09,.4),(-.1,.09,.4),(-.46,.07,.24),(-.46,-.07,.24)],"PigeonDark"); two(b,[(.1,-.07,.42),(.1,.07,.42),(.2,.05,.62),(.2,-.05,.62)],"PigeonDark"); two(b,[(.27,-.02,.58),(.27,.02,.58),(.35,0,.55)],"SignalYellow"); b.out("SM_Pigeon",True,False,6000)
for x,y in L.CAFE: place("SM_CafeSet",x,y,P0,(x*7+y*13)%90)
for x,y,a in L.STALLS: place("SM_Stall",x,y,P0,a)
for x,y,a in L.CARTS: place("SM_Cart",x,y,P0,a+90)
for x,y in L.FLAGS: place("SM_FlagPole",x,y,P0,-12)
for i,(x,y,z) in enumerate(L.speakers()): place("SM_SpeakerPair" if i<L.SEG_N else "SM_SpeakerPost",x,y,P0+z-1 if i<L.SEG_N else P0,L.SEG_A0+seg*i if i<L.SEG_N else math.degrees(math.atan2(fy-y,fx-x)))
for i,(x,y) in enumerate(L.SHRUBS): place("SM_Tub",x,y,P0); place("SM_Shrub",x,y,P0+1.5,i*61,.95+.12*(i%3))
for i,(x,y) in enumerate(L.STREET_TUBS): place("SM_Tub",x,y,L.grade(x)); place(*(("SM_FlowersTub",x,y,L.grade(x)+1.45,i*40) if i%3 else ("SM_Shrub",x,y,L.grade(x)+1.5,i*61,.9)))
for x,y,a in L.BENCHES: place("SM_Bench",x,y,P0,a)
RB=random.Random(77)
for cx_,cy_,n_ in((250,40,16),(384,118,9),(312,232,11),(60,40,12),(300,-80,8),(505,108,8)):
    for _ in range(n_): place("SM_Pigeon",cx_+RB.gauss(0,5),cy_+RB.gauss(0,5),P0,RB.uniform(0,360),RB.uniform(.9,1.1))
exec(compile(open(os.path.join(R,"blender","hqhelp.py"),encoding="utf-8").read(),"hqhelp.py","exec"))
exec(compile(open(os.path.join(R,"blender","hotel.py"),encoding="utf-8").read(),"hotel.py","exec"))
# street lamps (photo S10: white round twin heads) and signals along the kerbs (positions C)
b=B(); b.lathe([(.5,0),(.5,.8),(.28,1),(.18,28)],14,"PylonWhite")
for sy in (-1,1):
    for i in range(6):
        t0,t1=i/6,(i+1)/6; q=lambda t:(sy*4.5*t,28+1.6*math.sin(t*math.pi/2)); (y0,z0),(y1,z1)=q(t0),q(t1); b.poly([(-.1,y0,z0),(.1,y0,z0),(.1,y1,z1),(-.1,y1,z1)],"PylonWhite"); b.poly([(.1,y0,z0-.2),(-.1,y0,z0-.2),(-.1,y1,z1-.2),(.1,y1,z1-.2)],"PylonWhite"); b.poly([(.1,y0,z0-.2),(.1,y1,z1-.2),(.1,y1,z1),(.1,y0,z0)],"PylonWhite"); b.poly([(-.1,y1,z1-.2),(-.1,y0,z0-.2),(-.1,y0,z0),(-.1,y1,z1)],"PylonWhite")
    b.lathe([(0,30),(.9,29.8),(1.15,29.4),(1.1,29.2)],24,"PylonWhite",0,sy*4.9); b.lathe([(1.1,29.2),(.6,28.8),(0,28.7)][::-1],24,"LampGlow",0,sy*4.9)
b.out("SM_StreetLamp",True)
b=B(); b.lathe([(.45,0),(.35,.6),(.2,1),(.16,14)],12,"BronzePole")
for y,z in ((.7,9),(-.7,9)):
    b.box(-.45,y-.45,z,.45,y+.45,z+3.4,"SignalYellow")
    for i,m_ in enumerate(("LensGreen","LensAmber","LensRed")): 
        for sx in (-1,1): b.lathe([(.33,0),(0,0)],14,m_) if False else b.poly([(sx*.47,y+sx*.32*math.cos(t*math.pi/6),z+.6+i*1.1+.32*math.sin(t*math.pi/6)) for t in range(12)],m_)
b.out("SM_Signal")
S_=ccw(L.SITE)
for p_,q_ in edges(S_):
    ln=math.dist(p_,q_); ux,uy=(q_[0]-p_[0])/ln,(q_[1]-p_[1])/ln
    if ln<60: continue
    for i in range(int(ln//110)): s_=55+i*110; x,y=p_[0]+ux*s_-uy*2.5,p_[1]+uy*s_+ux*2.5; place("SM_StreetLamp",x,y,L.grade(x),math.degrees(math.atan2(uy,ux))); LT.append(dict(k="street",p=(x,y,L.grade(x)+28)))
for x,y,yw in ((612,-322,0),(610,512,90),(-432,524,0),(-118,-312,90)): place("SM_Signal",x,y,L.grade(x),yw)
b=B(); b.lathe([(11000*math.cos(math.radians(a)),11000*math.sin(math.radians(a))) for a in range(0,91,6)],60,"Stars"); b.out("SM_StarDome",True,False); place("SM_StarDome",0,0,0)
# Bridges to WTC 7 and over West St
b=B(); y0,y1=max(p[1] for p in L.WTC6)-5,min(p[1] for p in L.WTC7)
xa=L.m(481,0)[0]; b.box(xa,y0,L.PLAZA-3,xa+120,y1,L.PLAZA,"PlazaPaving")
for x in (xa,xa+118.8): b.box(x,y0,L.PLAZA,x+1.2,y1,L.PLAZA+3.5,"PlazaStone","B")
xb=L.m(554,0)[0]; b.box(xb,y0,L.PLAZA-2,xb+22,y1,L.PLAZA,"BronzeMetal")
for x in (xb,xb+21.7): b.box(x,y0,L.PLAZA,x+.3,y1,L.PLAZA+11,"ShopGlass")
b.box(xb,y0,L.PLAZA+11,xb+22,y1,L.PLAZA+12,"BronzeMetal"); b.out("SM_BridgesVesey"); place("SM_BridgesVesey")
def tube(name,p,q,w,z,h):
    b=B(); ln=math.dist(p,q); ux,uy=(q[0]-p[0])/ln,(q[1]-p[1])/ln; o=lambda s,t:(p[0]+ux*s-uy*t,p[1]+uy*s+ux*t); r=[o(0,-w/2),o(ln,-w/2),o(ln,w/2),o(0,w/2)]
    b.prism(r,z-3,z,"BronzeMetal"); b.wall(r,z,z+h,"ShopGlass"); b.prism(r,z+h,z+h+1.5,"BronzeMetal")
    for i in range(int(ln//20)+1):
        for t in(-w/2,w/2): c=o(i*20,t); b.box(c[0]-.3,c[1]-.3,z,c[0]+.3,c[1]+.3,z+h,"BronzeMetal","TB")
    b.out(name); place(name)
tube("SM_NorthBridge",L.m(300,478),L.m(403,438),40,L.PLAZA,18); tube("SM_SouthBridge",L.m(335,745),L.m(500,722),22,L.PLAZA,13)

# ---------- CONTEXT: pavements round the traced block outlines. The buildings on them are in build_city.py
T=json.load(open(os.path.join(R,"..","reference","site_trace_px.json")))["tan"]; random.seed(11); NAMED=[((300,420),50,"WFC"),((215,560),44,"WFC"),((380,800),40,"WFC"),((90,420),34,"WFC"),((875,640),54,"Dark"),((640,780),40,"Dark"),((390,280),32,"Brick"),((670,280),14,"Stone")]
b={k:B() for k in("WFC","Dark","Brick","Stone","Walk")}; nctx=0
for poly in T:
    p=[L.m(*q) for q in poly]; cxp=sum(q[0] for q in poly)/len(poly); cyp=sum(q[1] for q in poly)/len(poly)
    A=abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
    if A<1500 or len(p)<4 or (470<cxp<580 and 300<cyp<355): continue
    if any(math.hypot(cxp-q[0],cyp-q[1])<6 for q in ()): continue
    nm=min(NAMED,key=lambda n:math.hypot(cxp-n[0][0],cyp-n[0][1])); near=math.hypot(cxp-nm[0][0],cyp-nm[0][1])<55
    st,kind=(nm[1],nm[2]) if near and A>12000 else (random.choice([5,6,8,10,12,16,20,24]) if A>5000 else random.choice([4,5,6,8]),random.choice(["Brick","Stone"]))
    g=L.grade(p[0][0]); pc=(sum(q[0] for q in p)/len(p),sum(q[1] for q in p)/len(p)); rw=[(x+(x-pc[0])/max(math.dist((x,y),pc),1)*14,y+(y-pc[1])/max(math.dist((x,y),pc),1)*14) for x,y in p]
    b["Walk"].wall(rw,g-4,g+.02,"Curb"); b["Walk"].cap(rw,g+.02,"Sidewalk")
    col_=(random.random(),random.random(),random.random()); b[kind].col=col_; bay=1.5+1.2*col_[0]; nctx+=1
    continue                                                # bodies now come from the city data (build_city.py)
    for e0,e1 in edges(p): nb=max(1,round(math.dist(e0,e1)*FT/bay)); hv=(st*13)*FT; b[kind].poly([(*e0,g-3),(*e1,g-3),(*e1,g+st*13),(*e0,g+st*13)],"Ctx"+kind,None,((0,-3*FT),(nb,-3*FT),(nb,hv),(0,hv)))
    b[kind].cap(p,g+st*13,"RoofGravel")
for k,q in b.items():
    if q.f: q.out("SM_Context_"+k); place("SM_Context_"+k)

exec(compile(open(os.path.join(R,"blender","plaza_pack.py"),encoding="utf-8").read(),"plaza_pack.py","exec"))
exec(compile(open(os.path.join(R,"blender","upper.py"),encoding="utf-8").read(),"upper.py","exec"))
exec(compile(open(os.path.join(R,"blender","lowroofs.py"),encoding="utf-8").read(),"lowroofs.py","exec"))
exec(compile(open(os.path.join(R,"blender","hotel2.py"),encoding="utf-8").read(),"hotel2.py","exec"))
exec(compile(open(os.path.join(R,"blender","lobby.py"),encoding="utf-8").read(),"lobby.py","exec"))
exec(compile(open(os.path.join(R,"blender","themes.py"),encoding="utf-8").read(),"themes.py","exec"))
exec(compile(open(os.path.join(R,"blender","rooms.py"),encoding="utf-8").read(),"rooms.py","exec"))
json.dump(CABS,open(os.path.join(OUT,"cabs.json"),"w"))
_pj=os.path.join(OUT,"placements.json"); OLD=json.load(open(_pj))["stats"] if os.path.exists(_pj) else {}      # unchanged meshes keep their FBX
for ob in list(bpy.context.collection.objects):
    if DRAFT: break                                          # a look in the browser needs no FBX files
    if STATS[ob.name].get("helper") and not STATS[ob.name].get("export"): continue
    if not STATS[ob.name].get("export") and OLD.get(ob.name,{}).get("hash")==STATS[ob.name]["hash"] and os.path.exists(os.path.join(OUT,ob.name+".fbx")): continue
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(colors_type="LINEAR",filepath=os.path.join(OUT,ob.name+".fbx"),use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",axis_forward="-Y",axis_up="Z",mesh_smooth_type="FACE",add_leaf_bones=False,bake_anim=False)
json.dump(dict(placements=PL,stats=STATS,lights=[dict(k=l['k'],p=[round(v*FT,3) for v in l['p']],**{q:l[q] for q in ("lm","r","c") if q in l}) for l in LT]),open(os.path.join(OUT,"placements.json"),"w"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R,"blender","wtc_parts.blend"))
print("RESULT meshes",len(STATS),"placements",len(PL),"context",nctx,"drawn tris",sum(STATS[p["mesh"]]["tris"] for p in PL))
