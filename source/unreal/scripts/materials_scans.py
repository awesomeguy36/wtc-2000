# Surfaces with scanned grain (export/looks.json, CC0 scans of ambientCG; tools/looks.py, tools/scans.py). Runs with the helpers of materials.py; replaces the plain colours made there
import re
LOOKS=json.load(open(R+"/export/looks.json")); FACI=json.load(open(R+"/export/scans.json"))["fac"]; SM={}
def hl(g): return re.sub(r"\bh3\(","q_.h(",re.sub(r"\bsat\(","saturate(",re.sub(r"\bfract\(","frac(",re.sub(r"\bmix\(","lerp(",re.sub(r"\bvec([234])\b",r"float\1",g)))))
FW="#define fwm(P_) max(max(length(ddx(P_)),length(ddy(P_))),1e-5)\n"
LV="1"+hashlib.md5((MATSRC+USRC).encode()).hexdigest(); BUILT=set()                 # raise the number when the recipe below changes; then every surface is built again
def fresh(n,data):                                           # only what changed is built again: every build takes long
    if not changed("look:"+n,(LV+data).encode()) and EA.does_asset_exist("/Game/Materials/M_"+n): SM[n]=EA.load_asset("/Game/Materials/M_"+n); return False
    BUILT.add(n); return True
for n,v in LOOKS.items():
    if not fresh(n,json.dumps(v,sort_keys=True)+("s2" if n in ("DeckBlue","DeckBench") else "")): continue
    if n in ("PylonWhite",) and not EA.does_asset_exist("/Game/Materials/M_"+n): continue
    m=new(n); U=dict(UV=(uv(m),"")); C0="float3 C=float3(%g,%g,%g); "%tuple(v["c"]); pat=hl(v["pat"]); t=v["tile"]
    head=HASH+FW+f"float2 p=float2(UV.x,1-UV.y), q=UV/{t}; "+C0
    if "q" in re.findall(r"\bq\b(?=[=+])",v["pat"]): su=custom(m,head+pat+" return q;",U,(),CO.CMOT_FLOAT2)
    else: su=uv(m,t)
    X=samp(m,"Sc_"+v["scan"],su); N_=samp(m,"Sc_"+v["scan"]+"_N",su); G=tex(m,"Grunge",3.3)
    e=custom(m,head+pat+f""" float3 x=max(1+(X*4-1)*{v['k']},.03); Ro=saturate(lerp({v['r0']},{v['r1']},Rs)+(G.g-.5)*.08); No=normalize(float3(N.xy*{v['nk']},1)); return saturate(C*x*(1.05-.10*G.g)*(1.03-.06*G.r));""",dict(UV=(uv(m),""),X=(X,"RGB"),Rs=(X,"A"),N=(N_,"RGB"),G=(G,"RGB")),OUT); wire(m,e); scalar(m,v["metal"],MP.MP_METALLIC); SM[n]=m
# ---------- buildings of the city: scanned facades. The wall takes the colour of the building (vertex colour), the frames and glass stay as in the picture. UV counts pictures; every window has its own number, so lit rooms do not repeat
for i,f in enumerate(FACI):
    if not fresh(f"CityF{i}",json.dumps(f,sort_keys=True)): continue
    m=new(f"CityF{i}"); X=samp(m,f"Fac{i}",ex(m,"TextureCoordinate")); N_=samp(m,f"Fac{i}_N",ex(m,"TextureCoordinate")); w=f["wall"]; lw=.2126*w[0]+.7152*w[1]+.0722*w[2]; dark=i in(5,9); vc=ex(m,"VertexColor")
    e=custom(m,HASH+f"""float2 u=float2(UV.x,1-UV.y)*float2({f['nx']},{f['ny']}); float2 i=floor(u); float gl=saturate(1-A*2.2), wl=saturate((A-.7)*4); float3 h=q_.h(float3(i.x*1.7+VCC.r*911,i.y*2.3+VCC.g*733,VCC.b*517)); float3 z=q_.h(float3(floor(i.x/4)*3.1+VCC.g*311,i.y*5.3+VCC.r*97,VCC.b*211));
float lum=dot(X,float3(.2126,.7152,.0722)); float3 wall=VCC*lerp(X/float3({w[0]},{w[1]},{w[2]}),(lum/{lw:.4f}).xxx,.45); float3 c=lerp({'X*lerp(float3(1,1,1),VCC*3.2,.5)' if dark else 'lerp(X,VCC*lum/%.4f,.35)'%lw},wall,wl*{0.0 if dark else 1.0}); float3 g=lerp(X,float3(.022,.028,.033),.45)*(.7+.6*h.x); c=lerp(c,g,gl);
c*=(.86+.28*G.r)*(1-.22*saturate(G2.g*1.6-.6)*(1-gl)); float far_=saturate(max(fwidth(u.x),fwidth(u.y))*1.6-.4); float on=lerp(step(lerp(h.y,z.x,.55),Lt*.40),Lt*.40,far_); Em=Nt*gl*on*lerp(float3(1,.72,.42),float3(.92,.96,1),step(.72,z.z)*(1-far_))*30*(.45+1.1*h.z)*(.5+saturate(lum*3)); Ro=lerp(lerp(.45,.88,wl),.10,gl); Me=0; No=normalize(float3(N.xy*float2(1.1,1.1)*(1-far_*.7)+(gl>.5?(h.xy-.5)*.02:0),1)); return saturate(c);""",
      dict(UV=(uv(m),""),X=(X,"RGB"),A=(X,"A"),N=(N_,"RGB"),VCC=(vc,""),G=(samp(m,"Grunge",ex(m,"TextureCoordinate",u_tiling=.31,v_tiling=.23)),"RGB"),G2=(samp(m,"Grunge",ex(m,"TextureCoordinate",u_tiling=2.1,v_tiling=.35)),"RGB"),Nt=hour(m),Lt=hour(m,"Lit")),OUT+(("Em",F3),("Me",F1))); wire(m,e,True,True); scalar(m,.75,MP.MP_SPECULAR); SM[f"CityF{i}"]=m
# roofs, stone trim, water tanks: colour of the vertex, grain of the scan
for n,sc,t,nk,r0,r1,k in (("CityTrim","Concrete034",2.4,.9,.6,1.,1.1),("CityRoof","Concrete034",5.5,1.2,.85,1.,1.4),("CityTank","Wood051",1.6,1.,.8,1.,.9)):
    if not fresh(n,"trim"): continue
    m=new(n); X=tex(m,"Sc_"+sc,t); N_=tex(m,"Sc_"+sc+"_N",t); e=custom(m,f"""float3 x=max(1+(X*4-1)*{k},.05); Ro=lerp({r0},{r1},Rs); No=normalize(float3(N.xy*{nk},1)); return saturate(VC*x*(.72+.5*G.r)*(1-.3*saturate(G.g*1.6-.6)));""",dict(VC=(ex(m,"VertexColor"),""),X=(X,"RGB"),Rs=(X,"A"),N=(N_,"RGB"),G=(tex(m,"Grunge",9),"RGB")),OUT); wire(m,e); scalar(m,0,MP.MP_METALLIC); SM[n]=m
if fresh("CityShop","shop"):
    m=new("CityShop"); vc=ex(m,"VertexColor"); e=custom(m,HASH+"""float2 p=float2(UV.x,1-UV.y); float3 h=q_.h(float3(floor(p.x)*3.1+VCC.r*733,VCC.g*511,VCC.b*97+4)); float2 f=float2(frac(p.x),saturate(p.y)); float3 deep=lerp(float3(.03,.028,.026),float3(.30,.24,.17)*(.4+.8*G.r),.35*smoothstep(.9,.2,f.y)*(.4+h.x)); float mull=step(abs(f.x-.5),.008)+step(abs(f.y-.72),.012); float3 c=lerp(deep,float3(.05,.05,.05),saturate(mull)); Ro=lerp(.06,.4,saturate(mull)); No=float3(0,0,1); Em=Nt*(1-saturate(mull))*step(.3,h.y)*lerp(float3(1,.72,.42),float3(1,.93,.8),h.z)*(20+50*smoothstep(.2,1,f.y))*(.5+G.g); return c;""",dict(UV=(uv(m),""),VCC=(vc,""),G=(samp(m,"Grunge",ex(m,"TextureCoordinate",u_tiling=.8,v_tiling=.9)),"RGB"),Nt=hour(m)),OUT+(("Em",F3),)); wire(m,e,True,True); scalar(m,.8,MP.MP_SPECULAR); SM["CityShop"]=m
if fresh("Asphalt","v11"):                                  # worn street grey, close to the streets of the city around it
    m=new("Asphalt"); e=custom(m,"""float3 c=float3(1,.985,.96)*X*.135*(.75+.6*G.r)*(1-.45*C.b*smoothstep(.25,.75,G.g)*.5)*(1+.25*saturate(C.r*2-1.1)); Ro=saturate(.93-.18*G.g); No=normalize(float3(N.xy*.8,1)); return c;""",dict(X=(tex(m,"Asphalt",1.6),"RGB"),N=(tex(m,"Asphalt_N",1.6),"RGB"),G=(tex(m,"Grunge",21),"RGB"),C=(tex(m,"Grunge",8.3),"RGB")),OUT); wire(m,e); SM["Asphalt"]=m
for n_,k_,w_ in (("Asphalt",.75,.12),("RoofTan",1,.9),("DeckBlue",.9,.35),("DeckBench",.95,.8),("PaintWhite",.5,.2),("PaintYellow",.5,.2),("CityRoof",1,.95),("CityTrim",1,.95),("CityTank",1,.95)):
    if n_ in BUILT: snowy(n_,k_,w_,SM)
if fresh("FirNeedles","f2"):      # only the upper sides of the twigs carry snow, so the tree stays green
    UP={}; q_=[l for l in USRC.splitlines() if l.startswith('m=new("FirNeedles")')][0]; i_=USRC.index(q_); s_=USRC[i_:USRC.index("# snow in the air",i_)]
    a_="float cov=S*tw*.75*smoothstep(-.1,.7,N.z)*smoothstep(.30,.62,A.g);"; assert a_ in s_
    exec(s_.replace(a_,"float cov=S*tw*.7*smoothstep(.45,.95,abs(normalize(cross(ddx(WP),ddy(WP))).z))*smoothstep(.45,.74,A.g);")); SM["FirNeedles"]=UP["FirNeedles"]
for n in BUILT:
    ML.recompile_material(SM[n])
warn(f"WTCRESULT scans {len(SM)} materials, built {sorted(BUILT)}")
