# Buildings of the city with scanned facades. Outlines, heights and years: city data (as before). Facade kind, colours, shop fronts, cornices and roof plant are ESTIMATES in the manner of the district
FJ=json.load(open(R+"/export/scans.json"))["fac"]; BAY=[3.7,3.9,3.9,2.5,3.2,2.9,4.2,3.2,1.6,2.2]   # metres per window bay of each picture
sys.path.insert(0,os.path.join(R,"tools","city")); from geo import proj as _pj
class T_:                                                   # one mesh with its own corners per face: position, uv, colour, material
    def __init__(s): s.V,s.F,s.K,s.U,s.M,s.N=[],[],[],[],[],[]
    def quad(s,P,uv,k,m): i=len(s.V); s.V+=P; s.U+=uv; s.K+=[k]*4; s.F+=[(i,i+1,i+2),(i,i+2,i+3)]; s.N+=[s.mi(m)]*2
    def tri(s,P,uv,k,m): i=len(s.V); s.V+=P; s.U+=uv; s.K+=[k]*3; s.F.append((i,i+1,i+2)); s.N.append(s.mi(m))
    def mi(s,m):
        if m not in s.M: s.M.append(m)
        return s.M.index(m)
    def out(s,name):
        me=bpy.data.meshes.new(name); V=np.asarray(s.V,np.float32)*FT; F=np.asarray(s.F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set("use_smooth",np.zeros(len(F),bool)); me.update(calc_edges=True)
        a=me.color_attributes.new("Col","BYTE_COLOR","CORNER"); K=np.asarray([tuple(k[:3])+(1.,) for k in s.K],np.float32); a.data.foreach_set("color",K[F.ravel()].ravel()); u=me.uv_layers.new(name="UV"); u.data.foreach_set("uv",np.asarray(s.U,np.float32)[F.ravel()].ravel())
        for m in s.M: me.materials.append(mat(m))
        me.polygons.foreach_set("material_index",np.asarray(s.N,np.int32)); me.update(); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return len(F)
TL={}
def beam(t,p,q,no,a0,a1,z0,z1,k,m="CityTrim",e=0.,ends=True,low=False):   # box along a wall from p to q, standing from a0 to a1 feet outside it
    d=math.dist(p,q); 
    if d<.2: return
    ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d; w=lambda s,o,z:(p[0]+ux*s+no[0]*o,p[1]+uy*s+no[1]*o,z); s0,s1=-e,d+e; f=FT
    t.quad([w(s0,a1,z0),w(s1,a1,z0),w(s1,a1,z1),w(s0,a1,z1)],[(s0*f,z0*f),(s1*f,z0*f),(s1*f,z1*f),(s0*f,z1*f)],k,m); low or t.quad([w(s0,a1,z1),w(s1,a1,z1),w(s1,a0,z1),w(s0,a0,z1)],[(s0*f,a1*f),(s1*f,a1*f),(s1*f,a0*f),(s0*f,a0*f)],k,m); t.quad([w(s0,a0,z0),w(s1,a0,z0),w(s1,a1,z0),w(s0,a1,z0)],[(s0*f,a0*f),(s1*f,a0*f),(s1*f,a1*f),(s0*f,a1*f)],k,m)
    if ends:
        t.quad([w(s1,a1,z0),w(s1,a0,z0),w(s1,a0,z1),w(s1,a1,z1)],[(a1*f,z0*f),(a0*f,z0*f),(a0*f,z1*f),(a1*f,z1*f)],k,m); t.quad([w(s0,a0,z0),w(s0,a1,z0),w(s0,a1,z1),w(s0,a0,z1)],[(a0*f,z0*f),(a1*f,z0*f),(a1*f,z1*f),(a0*f,z1*f)],k,m)
def cbox(t,x,y,z0,z1,a,b_,yaw,k,m="CityTrim"):
    c,s=math.cos(yaw),math.sin(yaw); P=[(x+u*c-v*s,y+u*s+v*c) for u,v in ((-a,-b_),(a,-b_),(a,b_),(-a,b_))]
    for i in range(4):
        p,q=P[i],P[(i+1)%4]; d=math.dist(p,q)*FT; t.quad([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],[(0,z0*FT),(d,z0*FT),(d,z1*FT),(0,z1*FT)],k,m)
    t.quad([(*p,z1) for p in P],[(p[0]*FT,p[1]*FT) for p in P],k,"CityRoof" if m!="CityTank" else m)
def tank(t,x,y,z,r=6.2,h=12.):                               # wooden water tank on steel legs
    leg=(.05,.05,.052)
    for sx in (-1,1):
        for sy in (-1,1): cbox(t,x+sx*r*.62,y+sy*r*.62,z,z+9,.35,.35,0,leg)
    cbox(t,x,y,z+8.4,z+9,r*.95,r*.95,0,leg); n=14; kc=(.17,.115,.075)
    for i in range(n):
        a,b_=2*math.pi*i/n,2*math.pi*(i+1)/n; p,q=(x+r*math.cos(a),y+r*math.sin(a)),(x+r*math.cos(b_),y+r*math.sin(b_)); u0,u1=a*r*FT,b_*r*FT
        t.quad([(*p,z+9),(*q,z+9),(*q,z+9+h),(*p,z+9+h)],[(0,u0),(0,u1),(h*FT,u1),(h*FT,u0)],kc,"CityTank"); e=1.08; t.tri([(x+(p[0]-x)*e,y+(p[1]-y)*e,z+9+h),(x+(q[0]-x)*e,y+(q[1]-y)*e,z+9+h),(x,y,z+9+h+5)],[(u0,0),(u1,0),((u0+u1)/2,2)],(.13,.12,.11),"CityTank")
        for zz in (2,5,8,10.6): t.quad([(x+(p[0]-x)*1.012,y+(p[1]-y)*1.012,z+9+zz),(x+(q[0]-x)*1.012,y+(q[1]-y)*1.012,z+9+zz),(x+(q[0]-x)*1.012,y+(q[1]-y)*1.012,z+9.18+zz),(x+(p[0]-x)*1.012,y+(p[1]-y)*1.012,z+9.18+zz)],[(0,0)]*4,leg,"CityTrim")
def inside(p,x,y):
    c=False; n=len(p)
    for i in range(n):
        a,b_=p[i],p[i-1]
        if (a[1]>y)!=(b_[1]>y) and x<(b_[0]-a[0])*(y-a[1])/(b_[1]-a[1])+a[0]: c=not c
    return c
WCOL=dict(lime=(.46,.41,.33),buff=(.38,.29,.195),red=(.235,.125,.09),brown=(.17,.105,.075),white=(.52,.50,.455),grey=(.31,.31,.30),cream=(.54,.48,.375),dark=(.05,.05,.053),steel=(.24,.25,.26),granite=(.42,.31,.255))
OLDS=[(0,"red",2),(0,"buff",3),(0,"lime",3),(2,"brown",2),(2,"buff",2),(2,"lime",3),(3,"lime",3),(3,"cream",2),(4,"buff",3),(4,"lime",3),(7,"lime",4),(7,"cream",2),(7,"brown",1),(4,"red",1)]
NEWS=[(5,"dark",4),(9,"dark",3),(8,"white",2),(8,"granite",2),(6,"grey",2),(6,"white",2),(3,"white",2),(3,"grey",2),(1,"grey",2),(0,"white",2),(4,"brown",2),(5,"steel",2)]
def pickw(L_): return rnd.choices(L_,[q[2] for q in L_])[0][:2]
# buildings people know, by place and height (published), facade and colour from general knowledge of the building
KN=[((40.70972,-74.01091),732,5,"dark"),((40.70969,-74.01343),517,9,"dark"),((40.71109,-74.01026),583,9,"dark"),((40.7092,-74.0146),324,3,"cream"),((40.71383,-74.01302),481,4,"buff"),((40.71252,-74.00841),780,3,"cream"),((40.70819,-74.01056),544,7,"lime"),((40.7110,-74.0098),415,7,"lime"),((40.7130,-74.0106),300,7,"lime"),((40.70783,-74.00902),820,8,"steel"),((40.70705,-74.00988),807,7,"lime"),((40.70645,-74.00776),817,4,"lime"),((40.70723,-74.01184),657,3,"lime"),((40.70859,-74.01008),678,5,"dark"),((40.71201,-74.00865),547,7,"lime"),((40.71303,-74.00368),552,7,"lime"),((40.71363,-74.00223),544,3,"lime"),((40.70704,-74.01170),300,7,"lime")]
KN=[(tuple(_pj(np.array([[lo,la]]))[0]),h,st,c) for (la,lo),h,st,c in KN]
def ring_n(p):
    n=len(p); A2=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n)); return p if A2>0 else p[::-1]
def building(t,b,p,rich):                                   # rich 2: streets near the site, 1: next ring, 0: outer ring
    d,h,g,A,y=b[0],b[1],b[2],b[3],b[4]; p=ring_n([tuple(map(float,q)) for q in p]); c=np.mean(p,0); old_=not (h>170 and y>=1955 or y>=1965); st,cn=pickw(OLDS if old_ else NEWS)
    for (kx,ky),kh,ks,kc in KN:
        if math.hypot(kx-c[0],ky-c[1])<190 and abs(kh-h)<kh*.13: st,cn=ks,kc; old_=ks not in(5,8,9)
    j=rnd.uniform(.82,1.16); w=rnd.uniform(.97,1.03); K=tuple(min(.8,q*j*f) for q,f in zip(WCOL[cn],(w,1,2-w))); kt=tuple(min(.8,q*.75+.085+.1*sum(K)/3) for q in K) if old_ else tuple(q*.9+.01 for q in K); seedK=(K[0],K[1],K[2])
    z0=min(g,0)-(8 if rich else 25); gz=max(g,-ZREF+2); z1=gz+h; step=h>220 and A>8000 and y<1961 and len(p)<=60
    lv=[(1.,z0,z1-h*.68),(.76,z1-h*.68,z1-h*.40),(.55,z1-h*.40,z1-h*.10),(.30,z1-h*.10,z1)] if step else [(1.,z0,z1)]; pw,ph=BAY[st]/FT,12.; nx,ny=FJ[st]["nx"],FJ[st]["ny"]; oy=rnd.randrange(ny)
    top=None
    for li,(sc,a0,a1) in enumerate(lv):
        q=[(c[0]+(x-c[0])*sc,c[1]+(yy-c[1])*sc) for x,yy in p]; n=len(q); base=li==0 and rich>0; hb=rnd.choice((15,17,20)) if base else 0; f0=gz+hb if li==0 else a0; nf=max(1,round((a1-f0)/ph)); par=3.6 if rich else 0
        for i in range(n):
            e0,e1=q[i],q[(i+1)%n]; ln=math.dist(e0,e1)
            if ln<.5: continue
            no=((e1[1]-e0[1])/ln,-(e1[0]-e0[0])/ln); nb=max(1,round(ln/pw)) if ln>pw*.7 else 0
            if nb==0: beamu=[(0,0),(ln*FT,0),(ln*FT,(a1-f0)*FT),(0,(a1-f0)*FT)]; t.quad([(*e0,f0),(*e1,f0),(*e1,a1),(*e0,a1)],beamu,K,"CityTrim")
            else: ox=rnd.randrange(nx); u0,u1,v0,v1=ox/nx,(ox+nb)/nx,oy/ny,(oy+nf)/ny; t.quad([(*e0,f0),(*e1,f0),(*e1,a1),(*e0,a1)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],K,f"CityF{st}")
            if par:
                t.quad([(*e0,a1),(*e1,a1),(*e1,a1+par),(*e0,a1+par)],[(0,a1*FT),(ln*FT,a1*FT),(ln*FT,(a1+par)*FT),(0,(a1+par)*FT)],K,"CityTrim"); beam(t,e0,e1,no,-1.1,.35 if old_ else .12,a1+par,a1+par+.5,kt,e=.3); t.quad([(e1[0]-no[0],e1[1]-no[1],a1),(e0[0]-no[0],e0[1]-no[1],a1),(e0[0]-no[0],e0[1]-no[1],a1+par),(e1[0]-no[0],e1[1]-no[1],a1+par)],[(0,0),(ln*FT,0),(ln*FT,1.1),(0,1.1)],tuple(v*.6 for v in K),"CityTrim")
                if old_ and ln>8:
                    pr=min(3.2,1.1+h/90)*(1 if li==0 else .6); beam(t,e0,e1,no,0,pr,a1-1.1,a1,kt,e=pr); beam(t,e0,e1,no,0,pr*.6,a1-2.3,a1-1.1,kt,e=pr*.6); beam(t,e0,e1,no,0,.35,a1-5.2,a1-4.6,kt,e=.35)
                    if rich==2 and ln<260:
                        m=max(2,int(ln/5))
                        for s in range(m+1): x=.6+(ln-1.2)*s/m; r=lambda o:(e0[0]+(e1[0]-e0[0])*(x+o)/ln,e0[1]+(e1[1]-e0[1])*(x+o)/ln); beam(t,r(-.4),r(.7),no,0,pr*.85,a1-3.6,a1-1.1,kt,low=True)
                    if nf>7: zz=f0+round(nf*.72)*(a1-f0)/nf; beam(t,e0,e1,no,0,.8,zz-.7,zz+.3,kt,e=.8)
            if base:                                       # street front: piers, glass with a lit shop or lobby behind, name band, ledge
                zb=min(gz,0)-6; t.quad([(*e0,z0),(*e1,z0),(*e1,gz+1.2),(*e0,gz+1.2)],[(0,z0*FT),(ln*FT,z0*FT),(ln*FT,(gz+1.2)*FT),(0,(gz+1.2)*FT)],kt,"CityTrim"); modern=not old_; m=max(1,round(ln/(24 if modern else 15))) if ln>9 else 0
                if m==0: t.quad([(*e0,gz+1.2),(*e1,gz+1.2),(*e1,f0),(*e0,f0)],[(0,0),(ln*FT,0),(ln*FT,5),(0,5)],kt,"CityTrim")
                else:
                    o=rnd.randrange(40); zt=f0-(2.6 if old_ else 1.4); t.quad([(*e0,gz+1.2),(*e1,gz+1.2),(*e1,zt),(*e0,zt)],[(o,0),(o+m*(2 if modern else 1),0),(o+m*(2 if modern else 1),1),(o,1)],(rnd.random(),rnd.random(),rnd.random()),"CityShop"); t.quad([(*e0,zt),(*e1,zt),(*e1,f0),(*e0,f0)],[(0,0),(ln*FT,0),(ln*FT,.8),(0,.8)],kt,"CityTrim")
                    if rich==2 or ln>30:
                        for s in range(m+1):
                            x=min(max(ln*s/m,1.3),ln-1.3); hw=.75 if modern else 1.35; r=lambda o_:(e0[0]+(e1[0]-e0[0])*(x+o_)/ln,e0[1]+(e1[1]-e0[1])*(x+o_)/ln); beam(t,r(-hw),r(hw),no,0,.7,gz-2,zt+.2,kt)
                            if old_ and rich==2: beam(t,r(-hw-.25),r(hw+.25),no,0,.95,gz-2,gz+2.4,kt); beam(t,r(-hw-.2),r(hw+.2),no,0,.95,zt-1.,zt+.1,kt)
                    beam(t,e0,e1,no,0,1.2 if old_ else .5,f0-.6,f0+.5,kt,e=.8)
                    if old_ and rich==2:
                        for s in range(m):
                            if rnd.random()<.42: x0,x1=ln*(s+.12)/m,ln*(s+.88)/m; r=lambda o_:(e0[0]+(e1[0]-e0[0])*o_/ln,e0[1]+(e1[1]-e0[1])*o_/ln); kc=rnd.choice(((.30,.03,.03),(.03,.12,.07),(.03,.05,.16),(.32,.30,.26),(.05,.05,.05),(.35,.20,.03))); beam(t,r(x0),r(x1),no,0,.95,zt-2.3,zt-.3,kc)
        cap=[tuple(k_ if (q[k_[1]][0]-q[k_[0]][0])*(q[k_[2]][1]-q[k_[0]][1])-(q[k_[1]][1]-q[k_[0]][1])*(q[k_[2]][0]-q[k_[0]][0])>0 else k_[::-1]) for k_ in tessellate_polygon([[Vector((x,yy,0)) for x,yy in q]])]; kr=rnd.choice(((.13,.125,.12),(.20,.195,.18),(.28,.275,.26),(.09,.088,.085),(.36,.355,.34)))
        for k_ in cap: t.tri([(*q[v],a1) for v in k_],[(q[v][0]*FT,q[v][1]*FT) for v in k_],kr,"CityRoof")
        top=(q,a1,li)
        if (rich and d<2600 or d<7000 and li==len(lv)-1 and A>2500) and not (step and li==3):   # what stands on the roof
            xs,ys=[v[0] for v in q],[v[1] for v in q]; e0,e1=max(((q[i],q[(i+1)%n]) for i in range(n)),key=lambda e:math.dist(*e)); yaw=math.atan2(e1[1]-e0[1],e1[0]-e0[0]); inner=[(c[0]+(x-c[0])*.72,c[1]+(yy-c[1])*.72) for x,yy in q]; hole=[(c[0]+(x-c[0])*lv[li+1][0]*1.1,c[1]+(yy-c[1])*lv[li+1][0]*1.1) for x,yy in p] if li+1<len(lv) else None; used=[]
            def spot(r):
                for _ in range(14):
                    x,yy=rnd.uniform(min(xs),max(xs)),rnd.uniform(min(ys),max(ys))
                    if inside(inner,x,yy) and not(hole and inside(hole,x,yy)) and all(math.hypot(x-u[0],yy-u[1])>r+u[2] for u in used): used.append((x,yy,r)); return x,yy
            S_=math.sqrt(A)*sc
            if not hole and A>1800:
                s=spot(S_*.2)
                if s: a_,b2=S_*.13+3,S_*.09+3; hh=rnd.uniform(10,14)+(8 if h>300 else 0); cbox(t,*s,a1,a1+hh,a_,b2,yaw,K if old_ else kt); cbox(t,*s,a1+hh,a1+hh+.5,a_+.4,b2+.4,yaw,kt)
            if old_ and 55<h<420 and A>1500:
                for _ in range(1+(A>9000)): 
                    s=spot(8)
                    if s and rnd.random()<.8: tank(t,*s,a1+rnd.uniform(0,6))
            if rich:
                for _ in range(int(min(9,1+A/2600))):
                    s=spot(5)
                    if s: u_=rnd.uniform(2.2,4.5); cbox(t,*s,a1+.8,a1+.8+rnd.uniform(3,6),u_,rnd.uniform(1.8,3),yaw,rnd.choice(((.33,.335,.33),(.22,.225,.22),(.42,.42,.40))))
for b in rows:
    if b[0]>=12000: continue
    o,n=int(b[5]),int(b[6]); p=pts[o:o+n]; k=tile(b,p.mean(0)); k+=str(int(math.degrees(math.atan2(*p.mean(0)[::-1]))%360//60)) if k=="Near" else ""; building(TL.setdefault(k,T_()),b,p,2 if b[0]<1500 else 1 if b[0]<2600 else 0)
