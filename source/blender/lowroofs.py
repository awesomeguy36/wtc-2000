# Roofs of 4, 5, 6 WTC (v1.1): coping, mechanical penthouse with louvres, cooling towers, air handlers, ducts, vents, hatches, walkway pads. The aerial photo of March 2001 shows a pale, almost empty roof on 4 WTC and darker roofs with some plant on the others; every size and place here is an ESTIMATE.
def _ring(poly,o):                                           # outline moved outwards by o, corners mitred
    P=ccw(poly); r=[]
    for i in range(len(P)):
        a_,b_,c_=P[i-1],P[i],P[(i+1)%len(P)]; l1,l2=math.dist(a_,b_),math.dist(b_,c_); n1=((b_[1]-a_[1])/l1,-(b_[0]-a_[0])/l1); n2=((c_[1]-b_[1])/l2,-(c_[0]-b_[0])/l2); k=1+n1[0]*n2[0]+n1[1]*n2[1]; r.append((b_[0]+o*(n1[0]+n2[0])/k,b_[1]+o*(n1[1]+n2[1])/k))
    return r
def _edge(p,P): return min((lambda t:math.dist(p,(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t)))(max(0,min(1,((p[0]-a[0])*(c[0]-a[0])+(p[1]-a[1])*(c[1]-a[1]))/(math.dist(a,c)**2 or 1)))) for a,c in edges(P))
def fanunit(b,x,y,z,yaw,w,d,h,n):                            # packaged air handler: rounded case on rails, louvred sides, fans on top, pipes to the roof
    put(b,x,y,z,yaw,[(-w/2,-d/2+.3,0,w/2,-d/2+.7,.7,"DarkMetal"),(-w/2,d/2-.7,0,w/2,d/2-.3,.7,"DarkMetal"),(-w/2,-d/2,.7,w/2,d/2,h,"WhiteMetal","")]+[(-w/2+.5+i*w/6,-d/2-.05,1.4,-w/2+w/6-.1+i*w/6,-d/2,h-1,"Louvre") for i in range(6)]+[(-w/2+.5+i*w/6,d/2,1.4,-w/2+w/6-.1+i*w/6,d/2+.05,h-1,"Louvre") for i in range(6)])
    for i in range(n):
        u=loc(x,y,yaw,(i+.5)*w/n-w/2,0); r=min(w/n,d)*.40; b.lathe([(r*1.05,z+h),(r*1.05,z+h+.9),(r*.98,z+h+1.0),(r*.92,z+h+.9),(r*.90,z+h+.25),(0,z+h+.25)],22,"BrushedSteel",*u); b.lathe([(r*.22,z+h+.3),(r*.2,z+h+.75),(0,z+h+.8)],10,"DarkMetal",*u)
        for k in range(5): a=math.radians(72*k+20*i); bar3(b,(u[0]+r*.2*math.cos(a),u[1]+r*.2*math.sin(a),z+h+.55),(u[0]+r*.88*math.cos(a),u[1]+r*.88*math.sin(a),z+h+.5),.42,"DarkMetal",.05)
def roofscape(name,poly,zr,zt,seed,ph,nu,nv,top=None):
    b=B(); top and b.cap(_ring(poly,-1.2),zr+.04,top); R_=random.Random(seed); P=ccw(poly); O,I=_ring(poly,1.15),_ring(poly,-1.2)
    for i in range(len(P)):                                  # metal coping over the parapet, and its inner face
        j=(i+1)%len(P); b.poly([(*O[i],zt+.12),(*O[j],zt+.12),(*I[j],zt+.02),(*I[i],zt+.02)],"BronzeMetal"); b.poly([(*O[i],zt-.35),(*O[j],zt-.35),(*O[j],zt+.12),(*O[i],zt+.12)],"BronzeMetal"); b.poly([(*I[j],zr),(*I[i],zr),(*I[i],zt+.02),(*I[j],zt+.02)],"BronzeMetal")
    used=[]; ok_=lambda x,y,r:pip((x,y),P) and _edge((x,y),P)>r+5 and all(math.dist((x,y),q[:2])>r+q[2]+2.5 for q in used)
    xs,ys=[p[0] for p in P],[p[1] for p in P]; pick_=lambda r,n=4000:next(((x,y) for x,y in ((R_.uniform(min(xs),max(xs)),R_.uniform(min(ys),max(ys))) for _ in range(n)) if ok_(x,y,r)),None)
    for w,d,h in ph:                                         # penthouses: metal panels with a louvre band, door, ladder
        q=pick_(math.hypot(w,d)/2)
        if not q: continue
        x,y=q; used.append((x,y,math.hypot(w,d)/2)); yaw=math.degrees(math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0])); T=lambda u,v:loc(x,y,yaw,u,v); C=[T(-w/2,-d/2),T(w/2,-d/2),T(w/2,d/2),T(-w/2,d/2)]
        b.prism(C,zr,zr+h,"BronzeMetal","RoofGravel"); D=[T(-w/2-.25,-d/2-.25),T(w/2+.25,-d/2-.25),T(w/2+.25,d/2+.25),T(-w/2-.25,d/2+.25)]; b.wall(D,zr+h-.9,zr+h+.35,"BronzeMetal"); E=[T(-w/2+.5,-d/2+.5),T(w/2-.5,-d/2+.5),T(w/2-.5,d/2-.5),T(-w/2+.5,d/2-.5)]
        for i in range(4): j=(i+1)%4; b.poly([(*D[i],zr+h+.35),(*D[j],zr+h+.35),(*E[j],zr+h+.35),(*E[i],zr+h+.35)],"BronzeMetal"); b.poly([(*E[j],zr+h),(*E[i],zr+h),(*E[i],zr+h+.35),(*E[j],zr+h+.35)],"BronzeMetal"); b.poly([(*D[j],zr+h-.9),(*D[i],zr+h-.9),(*C[i],zr+h-.9),(*C[j],zr+h-.9)],"BronzeMetal")
        G_=[T(-w/2-.08,-d/2-.08),T(w/2+.08,-d/2-.08),T(w/2+.08,d/2+.08),T(-w/2-.08,d/2+.08)]
        for i in range(4):
            j=(i+1)%4; m_=max(1,round(math.dist(G_[i],G_[j])/9)); L_=lambda t:(G_[i][0]+(G_[j][0]-G_[i][0])*t,G_[i][1]+(G_[j][1]-G_[i][1])*t)
            for k in range(m_): b.poly([(*L_((k+.08)/m_),zr+h*.42),(*L_((k+.92)/m_),zr+h*.42),(*L_((k+.92)/m_),zr+h-1.6),(*L_((k+.08)/m_),zr+h-1.6)],"Louvre")
        put(b,*T(0,0),zr,yaw,[(-1.6,-d/2-.16,0,1.6,-d/2,7.1,"DarkMetal"),(-1.4,-d/2-.2,.1,1.4,-d/2-.14,6.95,"MatGrey"),(1.05,-d/2-.3,3.2,1.2,-d/2-.2,3.7,"BrushedSteel")])
        for u in (-w*.27,0,w*.27): fanunit(b,*T(u,0),zr+h,yaw,min(14,w*.2),min(10,d*.55),5.5,2)
        for u in (w/2-3,w/2-1.6): bar3(b,(*T(u,d/2+.5),zr),(*T(u,d/2+.5),zr+h+3),.13,"BrushedSteel")
        for k in range(int(h+2)): bar3(b,(*T(w/2-3,d/2+.5),zr+1+k),(*T(w/2-1.6,d/2+.5),zr+1+k),.09,"BrushedSteel")
        u0,u1=T(-w*.5,-d*.2),T(-w*.5-16,-d*.2)                # duct from the penthouse to the roof
        if ok_(*u1,1) or pip(u1,P): put(b,*T(-w/2-8,-d*.2),zr,yaw,[(-8,-1.7,2,8,1.7,5,"BrushedSteel"),(-8,-1.7,0,-4.8,1.7,2,"BrushedSteel")]+[(k-.12,-1.85,1.9,k+.12,1.85,5.1,"BrushedSteel") for k in (-4,0,4)])
    yaw=math.degrees(math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0]))
    for _ in range(nu):
        q=pick_(8.5)
        if q: used.append((*q,8.5)); fanunit(b,*q,zr,yaw+90*R_.randrange(2),R_.choice((12,14,16)),7,R_.choice((5,6,7)),2)
    for _ in range(nv):                                      # vents, mushroom fans, hatches, skylights
        q=pick_(3.2)
        if not q: continue
        used.append((*q,3.2)); k=R_.randrange(4)
        if k==0: b.lathe([(.5,zr),(.45,zr+2.4),(.95,zr+2.5),(1.0,zr+2.7),(.5,zr+3.3),(0,zr+3.45)],16,"BrushedSteel",*q)
        elif k==1: b.lathe([(1.5,zr),(1.5,zr+1.1),(1.9,zr+1.3),(2.0,zr+1.7),(1.5,zr+2.6),(.7,zr+3.0),(0,zr+3.05)],20,"WhiteMetal",*q)
        elif k==2: put(b,*q,zr,yaw,[(-1.6,-1.6,0,1.6,1.6,1.2,"DarkMetal"),(-1.75,-1.75,1.2,1.75,1.75,1.45,"BrushedSteel","")])
        else: put(b,*q,zr,yaw,[(-3,-2,0,3,2,.9,"WhiteMetal")]); a_=[loc(*q,yaw,u,v) for u,v in ((-2.8,-1.8),(2.8,-1.8),(2.8,1.8),(-2.8,1.8))]; t_=loc(*q,yaw,-1.4,0),loc(*q,yaw,1.4,0); z0,z1=zr+.9,zr+2.3; b.poly([(*a_[0],z0),(*a_[1],z0),(*t_[1],z1),(*t_[0],z1)],"DarkGranite"); b.poly([(*a_[2],z0),(*a_[3],z0),(*t_[0],z1),(*t_[1],z1)],"DarkGranite"); b.poly([(*a_[1],z0),(*a_[2],z0),(*t_[1],z1)],"DarkGranite"); b.poly([(*a_[3],z0),(*a_[0],z0),(*t_[0],z1)],"DarkGranite")
    U=[q for q in used if q[2]>8]                            # pipes on sleepers between the units
    for p,q in zip(U,U[1:]):
        for o in (-.45,.45):
            m_=(p[0],q[1]); a_=[(p[0]+o,p[1]),(m_[0]+o,m_[1]+o),(q[0],q[1]+o)]
            if all(pip((a_[k][0]+(a_[k+1][0]-a_[k][0])*t/6,a_[k][1]+(a_[k+1][1]-a_[k][1])*t/6),P) for k in (0,1) for t in range(7)): [bar3(b,(*a_[k],zr+.6),(*a_[k+1],zr+.6),.42,"BrushedSteel") for k in (0,1)]
    b.out(name,collide=False); place(name)
for n_,p_,ph_ in (("4",L.WTC4,((46,28,11),1,7,"PaintWhite")),("5",L.WTC5,((58,32,13),(34,24,11),3,13,None)),("6",L.WTC6,((56,32,13),3,12,None)),("7",L.WTC7,((92,50,16),(40,26,11),4,9,None))): roofscape(f"SM_WTC{n_}_Roof",p_,L.H["WTC"+n_]-1,L.H["WTC"+n_],int(n_),ph_[:-3],*ph_[-3:])
print("RESULT low roofs",{k:v["tris"] for k,v in STATS.items() if k.endswith("_Roof") and k[:6]=="SM_WTC"})
