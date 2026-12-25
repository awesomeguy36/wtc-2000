# bridges, Statue of Liberty, World Financial Center roofs, spires. Centre lines: US Census roads; spans and tower heights: published figures; everything else simplified
sys.path.insert(0,os.path.join(R,"tools","city")); from geo import proj
EV,EF,EK=[],[],[]
def add(vs,fs,c): i=len(EV); EV.extend(vs); EK.extend([c]*len(vs)); EF.extend(tuple(i+q for q in f) for f in fs)
BOXF=[(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7),(0,2,1),(0,3,2)]
def obox(o,u,s0,s1,t0,t1,z0,z1,c): P=lambda s,t:(o[0]+u[0]*s-u[1]*t,o[1]+u[1]*s+u[0]*t); q=[P(s0,t0),P(s1,t0),P(s1,t1),P(s0,t1)]; add([(*p,z0) for p in q]+[(*p,z1) for p in q],BOXF,c)
def ribbon(o,u,pr,t,w,c):                                   # thin beam following (s,z) points at sideways offset t
    for (s0,a),(s1,e) in zip(pr,pr[1:]):
        P=lambda s,q:(o[0]+u[0]*s-u[1]*q,o[1]+u[1]*s+u[0]*q); h=w/2; add([(*P(s0,t-h),a-h),(*P(s1,t-h),e-h),(*P(s1,t+h),e-h),(*P(s0,t+h),a-h),(*P(s0,t-h),a+h),(*P(s1,t-h),e+h),(*P(s1,t+h),e+h),(*P(s0,t+h),a+h)],BOXF,c)
STONE=(.27,.22,.16,.05); BLUE=(.13,.20,.26,.05); GREY=(.26,.27,.27,.05); RED=(.17,.14,.12,.05)
#       name          centre lat lon          axis a -> b (Census)                                span  side  tower deck  width colour
BR=[("Brooklyn",(40.70570,-73.99640),(40.71067,-74.00252),(40.69920,-73.98853),1595.5,930,276.5,130,85,STONE),("Manhattan",(40.70720,-73.99080),(40.71523,-73.99484),(40.69845,-73.98559),1470,725,336,135,120,BLUE),("Williamsburg",(40.71355,-73.97240),(40.71565,-73.97792),(40.71208,-73.96697),1600,596,335,135,118,GREY),
 ("Verrazzano",(40.60660,-74.04470),(40.60938,-74.03615),(40.60380,-74.05358),4260,1215,693,228,103,BLUE),("GeorgeWashington",(40.85170,-73.95270),(40.84990,-73.94400),(40.85331,-73.96074),3500,630,604,212,119,GREY),("Whitestone",(40.80150,-73.82950),(40.79305,-73.82404),(40.80316,-73.83051),2300,735,377,150,74,BLUE)]
g2=lambda p: proj(np.array([[p[1],p[0]]]))[0]
for n_,ce,a,e,span,side,ht,dk,wd,c in BR:
    A,E_,O=g2(a),g2(e),g2(ce); u=(E_-A)/np.linalg.norm(E_-A); O=A+u*np.dot(O-A,u); z=-ZREF; h=span/2; W2=wd/2; cam_=lambda s:z+dk-(dk*.10)*(min(1,abs(s)/h)**2)
    L0,L1=-h-side*1.9,h+side*1.9; N=24; pr=[(L0+(L1-L0)*i/N,0) for i in range(N+1)]; pr=[(s,cam_(s) if abs(s)<=h+side else max(z+30,z+dk*.9-(abs(s)-h-side)/(side*.9)*(dk*.9-35))) for s,_ in pr]
    for (s0,z0),(s1,z1) in zip(pr,pr[1:]): P=lambda s,t:(O[0]+u[0]*s-u[1]*t,O[1]+u[1]*s+u[0]*t); add([(*P(s0,-W2),z0-14),(*P(s1,-W2),z1-14),(*P(s1,W2),z1-14),(*P(s0,W2),z0-14),(*P(s0,-W2),z0),(*P(s1,-W2),z1),(*P(s1,W2),z1),(*P(s0,W2),z0)],BOXF,c)
    for s in list(np.arange(L0,-h-side+1,160))+list(np.arange(h+side,L1,160)): obox(O,u,s-5,s+5,-W2+4,W2-4,z-20,z+dk*.8 if abs(s)<h+side*1.3 else z+45,c)
    for s in (-h,h):
        if c is STONE:
            for t0,t1 in ((-W2-8,-W2+14),(-9,9),(W2-14,W2+8)): obox(O,u,s-22,s+22,t0,t1,z-20,z+240,c)
            obox(O,u,s-22,s+22,-W2-8,W2+8,z+225,z+ht,c); obox(O,u,s-28,s+28,-W2-14,W2+14,z-20,z+dk-14,c)
        else:
            for t in (-W2,W2): obox(O,u,s-12,s+12,t-9,t+9,z-20,z+ht,c)
            for zz in (dk*.45,dk+90 if ht>300 else dk+60,ht-22): obox(O,u,s-9,s+9,-W2,W2,z+zz,z+zz+20,c)
    for t in ((-W2,W2,-W2/3,W2/3) if n_ in("Brooklyn","Manhattan") else (-W2,W2)):
        cb=[(-h-side,cam_(h)+2)]+[(-h-side+side*i/6,cam_(h)+2+(z+ht-cam_(h)-2)*(i/6)**1.35) for i in range(1,7)]+[(-h+span*i/20,z+dk+12+(ht-dk-12)*(2*i/20-1)**2) for i in range(1,20)]; cb+=[(-s,q) for s,q in cb[:7][::-1]]
        ribbon(O,u,cb,t,3.2,c); [ribbon(O,u,[(s,cam_(s)),(s+.1,q)],t,1.1,c) for s,q in cb if q-cam_(s)>12]
# Queensboro (cantilever, spans 1182 and 984 ft, towers 350 ft) and Bayonne (arch, 1675 ft span)
A,E_=g2((40.76061,-73.96304)),g2((40.75228,-73.94409)); u=(E_-A)/np.linalg.norm(E_-A); O=A+u*np.dot(g2((40.75690,-73.95440))-A,u); z=-ZREF; obox(O,u,-2300,2300,-50,50,z+118,z+135,GREY); tw=[-1497,-315,315,1299]
for s in tw:
    for t in (-50,50): obox(O,u,s-12,s+12,t-8,t+8,z-20,z+350,GREY)
for t in (-50,50):
    pr=[(-1966,140)]+[(-1497,300),(-1200,205),(-906,165),(-612,205),(-315,300),(0,215),(315,300),(580,205),(807,165),(1034,205),(1299,300),(1760,140)]; ribbon(O,u,[(s,z+q) for s,q in pr],t,9,GREY)
    for s in range(-1900,1740,63): q=float(np.interp(s,[p[0] for p in pr],[p[1] for p in pr])); ribbon(O,u,[(s,z+135),(s+45,z+q)],t,3,GREY)
A,E_=g2((40.65403,-74.13404)),g2((40.63446,-74.14518)); u=(E_-A)/np.linalg.norm(E_-A); O=A+u*np.dot(g2((40.64190,-74.14220))-A,u); obox(O,u,-3300,3300,-40,40,z+138,z+151,GREY)
for t in (-40,40):
    pr=[(-837+1674*i/16,z+25+270*(1-(2*i/16-1)**2)) for i in range(17)]; ribbon(O,u,pr,t,14,GREY); [ribbon(O,u,[(s,z+145),(s+.1,q)],t,2.5,GREY) for s,q in pr if q>z+150]
for s in list(range(-3200,-840,150))+list(range(850,3300,150)): obox(O,u,s-4,s+4,-34,34,z-20,z+138,GREY)
# Statue of Liberty: ground to torch 305 ft, statue 151 ft; faces south-east. Simple original silhouette, about right at two miles
def ring(cx,cy,prof,n,c,sx=1.,rot=0):
    i0=len(EV); 
    for r,zz in prof: add([(cx+r*math.cos(2*math.pi*k/n+rot)*sx,cy+r*math.sin(2*math.pi*k/n+rot),zz) for k in range(n)],[],c)
    for j in range(len(prof)-1):
        for k in range(n): a=i0+j*n+k; b_=i0+j*n+(k+1)%n; EF.extend([(a,b_,b_+n),(a,b_+n,a+n)])
sx_,sy_=g2((40.68925,-74.04450)); COP=(.16,.33,.27,.02); GRAN=(.42,.37,.29,.02); z=-ZREF+15
ring(sx_,sy_,[(150,z-20),(150,z+20),(110,z+20),(1,z+21)],22,GRAN); obox((sx_,sy_),(.86,.5),-46,46,-46,46,z+18,z+65,GRAN); obox((sx_,sy_),(.86,.5),-32,32,-32,32,z+65,z+140,GRAN); obox((sx_,sy_),(.86,.5),-36,36,-36,36,z+140,z+154,GRAN)
ring(sx_,sy_,[(19,z+154),(17,z+175),(15,z+205),(13,z+228),(14.5,z+238),(9,z+246),(4.5,z+249),(5.5,z+254),(6.5,z+260),(5,z+266),(8.5,z+267),(8.5,z+269),(.5,z+270)],12,COP); ribbon((sx_,sy_),(.86,.5),[(10,z+240),(14,z+262),(16,z+288)],0,6,COP); ring(sx_+14,sy_+8,[(.5,z+286),(6,z+288),(6,z+292),(3.5,z+293),(4,z+299),(.5,z+305)],8,(.75,.52,.15,.0)); ribbon((sx_,sy_),(.86,.5),[(4,z+225),(10,z+214)],-12,8,COP)
# spires (published tip heights above the street)
for la,lo,zb,zt,r in ((40.74844,-73.98566,1224,1454,16),(40.75162,-73.97550,860,1046,26),(40.70693,-74.00973,800,927,34),(40.70637,-74.00765,850,952,18),(40.71240,-74.00835,680,792,30)):
    x,y=g2((la,lo)); zg=25; ring(x,y,[(r,zg+zb),(r*.55,zg+zb+(zt-zb)*.45),(r*.16,zg+zb+(zt-zb)*.72),(.4,zg+zt)],8,(.24,.36,.31,.05) if zt in(927,792) else (.34,.34,.33,.1),1,math.pi/8)
mesh("SM_CityBridges",EV,EF,EK); EV,EF,EK=[],[],[]
# World Financial Center: bodies keep the traced outlines; heights and copper roof shapes: 1 cut-off pyramid 577 ft, 2 dome 645 ft, 3 pyramid 739 ft, 4 stepped pyramid 500 ft (total heights published, tower plan 150-190 ft wide estimated)
# facades, notched corners, copper seams and the Winter Garden (v1.1)
COPR=(.17,.33,.265); GRN=(.43,.315,.255); t=T_()
def fac(P,z0,z1,st,k):                                      # facade round a closed outline
    nx,ny=FJ[st]["nx"],FJ[st]["ny"]; nf=max(1,round((z1-z0)/12.5))
    for p_,q_ in zip(P,P[1:]+P[:1]):
        ln=math.dist(p_,q_)
        if ln<.5: continue
        nb=max(1,round(ln*FT/BAY[st])); o=rnd.randrange(nx); v=rnd.randrange(ny); t.quad([(*p_,z0),(*q_,z0),(*q_,z1),(*p_,z1)],[(o/nx,v/ny),((o+nb)/nx,v/ny),((o+nb)/nx,(v+nf)/ny),(o/nx,(v+nf)/ny)],k,f"CityF{st}")
def flat_(P,z,k,m="CityRoof"):
    for i in range(1,len(P)-1): t.tri([(*P[0],z),(*P[i],z),(*P[i+1],z)],[(q_[0]*FT,q_[1]*FT) for q_ in (P[0],P[i],P[i+1])],k,m)
def slope(p0,p1,q0,q1,z0,z1,n=22):                          # copper roof face with standing seams
    for i in range(n):
        a,e=i/n,(i+1)/n; A_=lambda u,v:tuple((p0[j]+(p1[j]-p0[j])*u)*(1-v)+(q0[j]+(q1[j]-q0[j])*u)*v for j in (0,1))+(z0+(z1-z0)*v,)
        for r_ in range(4): v0,v1=r_/4,(r_+1)/4; sh=rnd.uniform(.86,1.12); t.quad([A_(a,v0),A_(e,v0),A_(e,v1),A_(a,v1)],[(a*9,v0*30),(e*9,v0*30),(e*9,v1*30),(a*9,v1*30)],tuple(c_*sh for c_ in COPR),"CityTrim")
for (px,py),hz,k in (((380,800),577,1),((215+45,560),645,2),((232,412),739,3),((97,412),500,4)):
    x,y=L.m(px,py); s=94 if k in(2,3) else 88; r=math.radians(0 if k in(2,3,4) else 16); cr,sr=math.cos(r),math.sin(r); hb={1:530,2:560,3:620,4:430}[k]
    def sq(h_,c_=0,n_=0):                                   # square with stepped corners
        L_=[(h_-n_,-h_),(h_-n_,-h_+n_),(h_,-h_+n_)] if n_ else [(h_,-h_)]; out=[]
        for a in range(4): ca,sa=[(1,0),(0,1),(-1,0),(0,-1)][a]; out+=[(x+(u*ca-v*sa)*cr-(u*sa+v*ca)*sr,y+(u*ca-v*sa)*sr+(u*sa+v*ca)*cr) for u,v in L_]
        return out
    # more glass with height, as the real towers: stone with square windows, then bands, then nearly all glass
    P1,P2,P3=sq(s*1.25,0,14),sq(s*1.1,0,12),sq(s,0,10); fac(P1,20,hb*.33,0,GRN); fac(P2,hb*.33,hb*.70,8,GRN); fac(P3,hb*.70,hb,9,(.20,.22,.24))
    for P,z0,z1 in ((P1,-8,20),):
        for p_,q_ in zip(P,P[1:]+P[:1]):
            ln=math.dist(p_,q_); 
            t.quad([(*p_,z0),(*q_,z0),(*q_,z1),(*p_,z1)],[(0,0),(max(1,round(ln/22)),0),(max(1,round(ln/22)),1),(0,1)],(rnd.random(),.4,.6),"CityShop"); no=((q_[1]-p_[1])/ln,-(q_[0]-p_[0])/ln); beam(t,p_,q_,no,0,1.4,17,21,GRN,e=1.2)
            for i in range(max(2,round(ln/22))+1): u=min(max(ln*i/max(2,round(ln/22)),1.4),ln-1.4); w=lambda o_:(p_[0]+(q_[0]-p_[0])*(u+o_)/ln,p_[1]+(q_[1]-p_[1])*(u+o_)/ln); beam(t,w(-1.4),w(1.4),no,0,1.,z0,18,GRN)
    for P,z in ((P1,hb*.33),(P2,hb*.70),(P3,hb)):
        flat_(P,z,(.25,.24,.23)) if False else None
        cap=tessellate_polygon([[Vector((*v,0)) for v in P]])
        for a_,b_,c_ in cap:
            if (P[b_][0]-P[a_][0])*(P[c_][1]-P[a_][1])-(P[b_][1]-P[a_][1])*(P[c_][0]-P[a_][0])<0: b_,c_=c_,b_
            t.tri([(*P[v],z) for v in (a_,b_,c_)],[(P[v][0]*FT,P[v][1]*FT) for v in (a_,b_,c_)],(.26,.25,.24),"CityRoof")
        for p_,q_ in zip(P,P[1:]+P[:1]): ln=math.dist(p_,q_); beam(t,p_,q_,((q_[1]-p_[1])/ln,-(q_[0]-p_[0])/ln),-1.,.6,z-1.5,z+3.2,GRN,e=.5)
    if k==2:
        n=32; pr=[(s*.92,hb),(s*.92,hb+20)]+[(s*.86*math.cos(math.radians(a)),hb+20+(hz-hb-20)*math.sin(math.radians(a))) for a in (0,12,24,36,48,60,72,82,89.5)]
        for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
            for i in range(n):
                a,e=2*math.pi*i/n,2*math.pi*(i+1)/n; sh=rnd.uniform(.88,1.1); c_=lambda r_,a_,z_:(x+r_*math.cos(a_),y+r_*math.sin(a_),z_); t.quad([c_(r0,a,h0),c_(r0,e,h0),c_(r1,e,h1),c_(r1,a,h1)],[(a*20,h0*FT),(e*20,h0*FT),(e*20,h1*FT),(a*20,h1*FT)],tuple(q_*sh for q_ in COPR),"CityTrim")
    elif k==4:
        for i in range(4): P=sq(s*(1-.22*i)); a,e=hb+i*(hz-hb)/4,hb+(i+1)*(hz-hb)/4; [slope(p_,q_,p_,q_,a,e,16) for p_,q_ in zip(P,P[1:]+P[:1])]; flat_(P,e,COPR,"CityTrim")
    else:
        P,Q=sq(s*.98),sq(s*(.55 if k==1 else .015)); [slope(p_,q_,a_,b_,hb+3,hz) for p_,q_,a_,b_ in zip(P,P[1:]+P[:1],Q,Q[1:]+Q[:1])]; flat_(Q,hz,COPR,"CityTrim")
# Winter Garden between 2 and 3 WFC: glass hall of stepped barrel vaults, about 120 ft high (published); width, length and steps are ESTIMATES
wx,wy=L.m(268,484); 
for x0,x1,R_ in ((-128,-84,42),(-84,-40,50),(-40,42,60),(42,70,50),(70,92,42)):
    n=16; zb=R_+2 
    pr=[(R_,0)]+[(R_*math.cos(math.pi*i/n),zb+R_*math.sin(math.pi*i/n)) for i in range(n+1)]+[(-R_,0)]
    for (y0,h0),(y1,h1) in zip(pr,pr[1:]):
        m=max(1,round((x1-x0)/9)); l=math.hypot(y1-y0,h1-h0); t.quad([(wx+x0,wy+y0,h0+8),(wx+x0,wy+y1,h1+8),(wx+x1,wy+y1,h1+8),(wx+x1,wy+y0,h0+8)][::-1],[(m/16,0),(0,0),(0,max(1,round(l/9))/10),(m/16,max(1,round(l/9))/10)],(.16,.20,.20),"CityF9")
    for xx in (x0,x1):
        for i in range(1,len(pr)-1): q_=[(wx+xx,wy+pr[0][0],8),(wx+xx,wy+pr[i][0],pr[i][1]+8),(wx+xx,wy+pr[i+1][0],pr[i+1][1]+8)]; t.tri(q_ if xx==x1 else q_[::-1],[(v[1]*FT/24,v[2]*FT/24) for v in (q_ if xx==x1 else q_[::-1])],(.16,.20,.20),"CityF9")
        for (y0,h0),(y1,h1) in zip(pr,pr[1:]):              # steel arch at every step
            o_=lambda r_,yv,hv:(yv*(R_+r_)/R_,hv+(r_ if hv>zb-1 else 0)); a_,b_,c_,d_=o_(1.2,y0,h0),o_(1.2,y1,h1),o_(-1.2,y1,h1),o_(-1.2,y0,h0)
            for sg in (-.8,.8): q_=[(wx+xx+sg,wy+v[0],v[1]+8) for v in (a_,b_,c_,d_)]; t.quad(q_ if sg>0 else q_[::-1],[(0,0),(1,0),(1,1),(0,1)],(.20,.27,.25),"CityTrim")
            t.quad([(wx+xx-.8,wy+a_[0],a_[1]+8),(wx+xx+.8,wy+a_[0],a_[1]+8),(wx+xx+.8,wy+b_[0],b_[1]+8),(wx+xx-.8,wy+b_[0],b_[1]+8)],[(0,0),(1,0),(1,1),(0,1)],(.20,.27,.25),"CityTrim")
print("RESULT WFC",t.out("SM_WFC"),t.M)
