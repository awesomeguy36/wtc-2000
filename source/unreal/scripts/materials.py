# ---------- material helpers
def new(n):
    p="/Game/Materials/M_"+n
    if n in ("HotelCeiling","HotelWall") and EA.does_asset_exist(p): EA.delete_asset(p)      # their first graphs stayed behind broken when cleared, so start fresh
    if EA.does_asset_exist(p): m=EA.load_asset(p); ML.delete_all_material_expressions(m); return m
    return AT.create_asset("M_"+n,"/Game/Materials",unreal.Material,unreal.MaterialFactoryNew())
def ex(m,c,**k):
    e=ML.create_material_expression(m,getattr(unreal,"MaterialExpression"+c),-600,0)
    for a,b in k.items(): e.set_editor_property(a,b)
    return e
def con(a,ao,b,bi): assert ML.connect_material_expressions(a,ao,b,bi),(a.get_name(),ao,b.get_name(),bi)
def prop(e,o,p): assert ML.connect_material_property(e,o,p),(e.get_name(),o,p)
def scalar(m,v,p): prop(ex(m,"Constant",r=v),"",p)
def col(m,c): return ex(m,"Constant3Vector",constant=unreal.LinearColor(*c,1))
def uv(m,metres=1): return ex(m,"TextureCoordinate",u_tiling=1/metres,v_tiling=1/metres)
def samp(m,n,u):
    s=ex(m,"TextureSample",texture=T["T_"+n]); con(u,"",s,"UVs"); ST=unreal.MaterialSamplerType
    s.set_editor_property("sampler_type",ST.SAMPLERTYPE_NORMAL if n.endswith("_N") else ST.SAMPLERTYPE_MASKS if n in MASK else ST.SAMPLERTYPE_COLOR); return s
def tex(m,n,metres): return samp(m,n,uv(m,metres))
def seed(m): return ex(m,"ScalarParameter",parameter_name="Seed",default_value=.5,use_custom_primitive_data=True,primitive_data_index=0)
def custom(m,code,ins,outs=(),kind=CO.CMOT_FLOAT3):
    """HLSL node: ins name -> (expression, output); outs = extra (name, type)."""
    if "VC" in ins:                                         # interpolated vertex colours wobble in the last digits; snap them, or hashes turn into per-pixel noise
        import re; hd=HASH if code.startswith(HASH) else ""; code=hd+"float3 VQ=floor(VC*255+.5)/255;\n"+re.sub(r"\bVC\b","VQ",code[len(hd):])
    e=ex(m,"Custom"); L=[]
    for n in ins: i=unreal.CustomInput(); i.set_editor_property("input_name",n); L.append(i)
    e.set_editor_property("inputs",L); O=[]
    for n,t in outs: o=unreal.CustomOutput(); o.set_editor_property("output_name",n); o.set_editor_property("output_type",t); O.append(o)
    if O: e.set_editor_property("additional_outputs",O)
    e.set_editor_property("output_type",kind); e.set_editor_property("code",code)
    for n,(a,ao) in ins.items(): con(a,ao,e,n)
    return e
F1,F3=CO.CMOT_FLOAT1,CO.CMOT_FLOAT3; M={}
# ---------- one shared switch for the hour: Night 0..1 and Lit = share of offices with the lights on (set by AWTCSky)
MPCP="/Game/Materials/MPC_WTC"
if EA.does_asset_exist(MPCP): MPC=EA.load_asset(MPCP)
else:
    MPC=AT.create_asset("MPC_WTC","/Game/Materials",unreal.MaterialParameterCollection,unreal.MaterialParameterCollectionFactoryNew()); q_=[]
    for n_,v_ in (("Night",0.0),("Lit",.5)): c_=unreal.CollectionScalarParameter(); c_.set_editor_property("parameter_name",n_); c_.set_editor_property("default_value",v_); q_.append(c_)
    MPC.set_editor_property("scalar_parameters",q_); EA.save_loaded_asset(MPC)
if "Snow" not in [str(q.get_editor_property("parameter_name")) for q in MPC.get_editor_property("scalar_parameters")]:      # share of the ground under snow, set by AWTCSky
    q_=list(MPC.get_editor_property("scalar_parameters")); c_=unreal.CollectionScalarParameter(); c_.set_editor_property("parameter_name","Snow"); c_.set_editor_property("default_value",0.0); q_.append(c_); MPC.set_editor_property("scalar_parameters",q_); EA.save_loaded_asset(MPC)
def hour(m,n="Night"): return (ex(m,"CollectionParameter",collection=MPC,parameter_name=n),"")
def wpos(m): return (ex(m,"WorldPosition"),"")
HASH="struct H_{float3 h(float3 p){p=frac(p*float3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return frac((p.xxy+p.yxx)*p.zyx);}}; H_ q_;\n"
def wire(m,e,n=True,em=False):
    prop(e,"return" if False else "",MP.MP_BASE_COLOR); prop(e,"Ro",MP.MP_ROUGHNESS)
    if n: prop(e,"No",MP.MP_NORMAL)
    if em: prop(e,"Em",MP.MP_EMISSIVE_COLOR)
OUT=(("Ro",F1),("No",F3))
# ---------- metal skins: every sheet gets its own tone, gloss and a hair of tilt, plus shallow waviness, so seams and panels read up close
def metal(n,c,rough,var=.1,wave=.35,tilt=.012,dirt=.12,metallic=1):
    m=new(n); e=custom(m,HASH+f"""float3 h=q_.h(float3(VC.r*611.3+Seed*97.1,VC.g*523.7+Seed*311.9,VC.b*401.1));
float streak=S.g, smudge=B.b, grain=B.r;
Ro=saturate({rough}+(h.x-.5)*{var}+(streak-.5)*{dirt}+(smudge-.5)*.03);
No=normalize(float3(W.xy*{wave}+(h.yz-.5)*{tilt}*2,1));
float3 c=float3({c[0]},{c[1]},{c[2]})*(1+(h.y-.5)*{var})*(1-{dirt}*.8*saturate(streak*1.4-.45));
return saturate(c*lerp(float3(1.012,1,.985),float3(.985,1,1.015),h.z));""",dict(VC=(ex(m,"VertexColor"),""),Seed=(seed(m),""),S=(tex(m,"Metal",5.5),"RGB"),B=(tex(m,"Metal",.9),"RGB"),W=(tex(m,"Metal_N",2.7),"RGB")),OUT)
    wire(m,e); scalar(m,metallic,MP.MP_METALLIC); M[n]=m; return m
# photos S9, S10: pale satin sheet, bright even in shade, with two dark polished strips in the base columns
# Aluminium of the towers: sheets rolled and brushed lengthways, each one slightly bowed, hung in 3-column x 3-storey units that differ a little in tone (staggered joints, S9, S24), rain dirt under the joints
def skin(n,c,rough,metallic,k=1):
    m=new(n); e=custom(m,HASH+f"""float2 p=float2(UV.x,1-UV.y); float st0=floor(WP.z/365.76); float k3=floor((p.x+91.44)/3.048); float3 u3=q_.h(float3(k3*7.1+3,floor((st0+fmod(k3,3))/3)*5.3+11,19)); float3 h=q_.h(float3(VC.r*611.3+Seed*97.1,VC.g*523.7+Seed*311.9,VC.b*401.1));
float fw=max(length(ddx(p)),length(ddy(p))); float near_=saturate(1.3-fw*18); float streak=S.g, fine=S2.r, dirt=G.g; float v=frac((WP.z-34.3)/365.76); float under=smoothstep(.55,1,v)*smoothstep(.45,.8,D.g); float run=smoothstep(.5,.85,D.r)*(.35+.65*v);
Ro=saturate({rough}+(h.x-.5)*.07+(u3.x-.5)*.05+(streak-.5)*.10*near_+(dirt-.5)*.05+under*.10);
float bow=(h.y-.5)*.030+(u3.y-.5)*.020; float wx=sin(p.x*9.7+h.z*40+p.y*.31)*.010, wy=sin(p.y*1.9+h.x*40)*.016+sin(p.y*4.3+h.y*31+p.x*3)*.006; No=normalize(float3(bow+(wx+(W.x)*.06)*{k},(h.z-.5)*.014+(wy+W.y*.05)*{k},1));
float3 c=float3({c[0]},{c[1]},{c[2]})*(1+(h.y-.5)*.07+(u3.z-.5)*.09)*(1-.10*near_*(fine-.45))*(1-.20*under-.13*run); return saturate(c*lerp(float3(1.015,1,.975),float3(.98,1,1.02),u3.x));""",
      dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),Seed=(seed(m),""),WP=wpos(m),S=(samp(m,"Metal",ex(m,"TextureCoordinate",u_tiling=2.2,v_tiling=.16)),"RGB"),S2=(samp(m,"Metal",ex(m,"TextureCoordinate",u_tiling=9,v_tiling=.5)),"RGB"),D=(samp(m,"Grunge",ex(m,"TextureCoordinate",u_tiling=1.3,v_tiling=.045)),"RGB"),G=(tex(m,"Grunge",7),"RGB"),W=(samp(m,"Metal_N",ex(m,"TextureCoordinate",u_tiling=.9,v_tiling=.22)),"RGB")),OUT)
    wire(m,e); scalar(m,metallic,MP.MP_METALLIC); M[n]=m
skin("Aluminium",(.80,.795,.785),.30,.86); metal("BasePanel",(.79,.775,.74),.46,.04,.05,.003,.05,.35); metal("BaseSteel",(.36,.345,.33),.19,.06,.10,.004,.05); metal("SpandrelMetal",(.27,.265,.255),.38,.10,.10,.004,.08,.7)
metal("BrushedSteel",(.64,.64,.65),.2,.08,.15,.004,.06); metal("HotelMetal",(.60,.595,.575),.36,.05,.06,.003,.05,.6); metal("BronzeMetal",(.026,.025,.0245),.34,.06,.08,.003,.06,.35)
metal("SphereBronze",(.60,.40,.185),.25,.02,.05,0,.025); metal("SpherePatina",(.105,.088,.068),.36,.10,.10,.004,.16,.85); metal("Brass",(.72,.50,.20),.17,.03,.04,0,.05); metal("Bronze2",(.33,.24,.17),.14,.02,.02,0,.03)
metal("StandInBronze",(.56,.36,.155),.36,.04,0,0,.12); metal("BronzePole",(.20,.145,.10),.34,.05,.1,0,.1); metal("DarkMetal",(.05,.05,.053),.38,.08,.15,.004,.08,.6)
# ---------- windows: one random blind and tone per pane, slightly uneven reflections
OFFICE="""float3 LitRoom(float i,float v,float fx,float3 a,float3 pane){ float3 fl=q_.h(a*float3(97,71,53)+3); float zone=floor((i+fl.x*9)/(4+floor(fl.y*9))); float3 z=q_.h(float3(zone*5.1+2,a.x*331+a.y*73,a.z*57+11)); float p=Lt*(fl.z>.80?1.7:fl.z<.34?.35:1.0); float on=step(z.x,p); float tube=smoothstep(.80,.86,v)*step(.18,fx)*step(fx,.82); return on*(.30+.55*v+1.5*tube)*(.75+.5*pane.y)*lerp(float3(1,.87,.62),float3(.90,1,.94),step(.55,z.y)); }"""
def window(n,cu,v0,v1,glassc,blind,lum=42):
    m=new(n); e=custom(m,HASH.replace("}; H_ q_;","};")+"H_ q_; struct R_{H_ q_; float Lt; "+OFFICE+"}; R_ r_; r_.Lt=Lt;\n"+f"""float2 u=float2(UV.x/{cu},((1-UV.y)-{v0})/({v1}-{v0})); float i=floor(u.x); float3 h=q_.h(float3(i*7.13+31,VC.r*517+Seed*97,VC.g*311+Seed*41)); float3 g=q_.h(float3(floor(i/6)*3.7+9,VC.b*217+Seed*57,5));
float drop=h.x<.6?0:.12+floor(h.y*4)*.16; if(g.x>.7) drop=.12+floor(g.y*4)*.16; float fy=max(fwidth(u.y),1e-4); float b=saturate((u.y-(1-drop))/fy+.5)*step(.01,drop); float slat=.86+.14*step(.35,frac(u.x*9));
float3 room=float3({glassc[0]},{glassc[1]},{glassc[2]})*(.6+h.z*1.6)*(1+1.4*smoothstep(.55,1,u.y));
Ro=.075; No=float3(0,0,1); Em=(1-b)*step(.55,g.z)*smoothstep(.9,.97,u.y)*step(.25,frac(u.x))*step(frac(u.x),.75)*float3(1,.95,.82)*900*(1-N);
Em+=N*{lum}*r_.LitRoom(i,saturate(u.y),frac(u.x),float3(VC.b,Seed,VC.r),h)*lerp(float3(1,1,1),float3(.55,.47,.36),b);
return lerp(room,float3({blind[0]},{blind[1]},{blind[2]})*slat*(.7+.5*h.z),b);""",dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),Seed=(seed(m),""),N=hour(m),Lt=hour(m,"Lit")),OUT+(("Em",F3),))
    wire(m,e,True,True); scalar(m,0,MP.MP_METALLIC); scalar(m,.9,MP.MP_SPECULAR); M[n]=m
window("TowerGlass",1.016,.343,2.68,(.020,.022,.020),(.21,.20,.175)); window("DarkGlass",1.0,0,1,(.016,.017,.017),(.24,.23,.21))
# ---------- sides of the tower covers: the lit rooms wash light onto them by night (same room pattern as TowerGlass). Strength is an ESTIMATE
m=new("AlumReveal"); e=custom(m,HASH.replace("}; H_ q_;","};")+"H_ q_; struct R_{H_ q_; float Lt; "+OFFICE+"}; R_ r_; r_.Lt=Lt;\n"+"""float2 p=float2(UV.x,1-UV.y); float i=floor(p.x/1.016), k=frac(p.x/1.016); k=min(k,1-k); float3 h=q_.h(float3(i*7.13+31,VC.r*517+Seed*97,VC.g*311+Seed*41)); float w=(p.y-.343)/2.337; float up=smoothstep(-.05,.12,w)*(1-smoothstep(.95,1.2,w)); float fall=lerp(1,.22,saturate((k-.1825)/.15));
Ro=.36+(h.x-.5)*.06; No=float3(0,0,1); Em=N*42*.28*fall*up*r_.LitRoom(i,.83,.5,float3(VC.b,Seed,VC.r),h); return float3(.80,.795,.785)*(1+(h.y-.5)*.07);""",dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),Seed=(seed(m),""),N=hour(m),Lt=hour(m,"Lit")),OUT+(("Em",F3),)); wire(m,e,True,True); scalar(m,.8,MP.MP_METALLIC); M["AlumReveal"]=m
# ---------- hotel skin. Panel: u counts 12 ft bays, v runs once up each sheet. Glass: every bay has one opening sash and two fixed panes over a low transom, all bluish mirror glass that reads as one band (photos S25, S33, S34); curtains and room lights by night
m=new("HotelPanel"); e=custom(m,HASH+"""float2 p=float2(UV.x,1-UV.y); float2 f=float2(frac(p.x*2),p.y), w=max(fwidth(float2(p.x*2,p.y)),1e-4); float3 h=q_.h(float3(floor(p.x*2)*3.3+7,VC.r*411,VC.g*233)); float j=saturate((.010-min(f.x,1-f.x))/w.x+.5)*saturate(.05/w.x)+saturate((.012-min(f.y,1-f.y))/w.y+.5)*saturate(.05/w.y); j=saturate(j);
Ro=saturate(.30+(h.x-.5)*.07+(S.g-.5)*.08+j*.4); No=normalize(float3((h.y-.5)*.022+W.x*.05,(h.z-.5)*.022+W.y*.05,1)); return float3(.70,.685,.65)*(1+(h.y-.5)*.09)*(1-.10*G.g)*(1-.75*j);""",dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),S=(tex(m,"Metal",5),"RGB"),G=(tex(m,"Grunge",3),"RGB"),W=(tex(m,"Metal_N",2.7),"RGB")),OUT); wire(m,e); scalar(m,.72,MP.MP_METALLIC); M["HotelPanel"]=m
m=new("HotelGlass"); e=custom(m,HASH+"""float2 p=float2(UV.x,1-UV.y); float i=floor(p.x), x=frac(p.x), fw=max(fwidth(p.x),1e-4); float3 h=q_.h(float3(i*7.13+31,VC.r*517,VC.g*311)); float dark=step(x,.36); float ed=min(min(abs(x-.012),abs(x-.36)),min(abs(x-.68),abs(x-.99))); float fy=max(fwidth(p.y),1e-4); float mull=max(saturate((.014-ed)/fw+.5)*saturate(.05/fw),saturate((.013-abs(p.y-.25))/fy+.5)*saturate(.05/fy)*step(.36,x)); float sill=saturate((.25-p.y)/fy+.5);
float cur=step(h.x,.62)*step(abs(x-.18),.17)*step(h.y*.17,abs(x-.18)); float3 c=dark>.5?lerp(float3(.13,.155,.17),float3(.30,.28,.24),cur*.4):float3(.20,.235,.255)*(.9+.2*h.z); c=lerp(c,float3(.26,.285,.30),sill*.5*(1-dark)); c=lerp(c,float3(.55,.54,.51),mull);
Me=lerp(dark>.5?.62:.78,.6,mull); Ro=lerp(.08,.35,mull); No=normalize(float3((h.xy-.5)*.012,1)); float on=step(h.z,Lt*.75+.05); Em=N*on*(1-mull)*(dark>.5?1:.10)*float3(1,.70,.38)*(cur>.5?16:34)*(.55+.6*p.y); return c;""",dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),N=hour(m),Lt=hour(m,"Lit")),OUT+(("Em",F3),("Me",F1))); wire(m,e,True,True); prop(e,"Me",MP.MP_METALLIC); scalar(m,.9,MP.MP_SPECULAR); M["HotelGlass"]=m
# ---------- plaza granite: about 40,000 grey and pink stones laid in 27 straight-coursed wedges round the fountain (S9, S12). Stone sizes estimated from S9
def paving(n,cx,cy,pink):
    m=new(n); m.set_editor_property("tangent_space_normal",False); e=custom(m,HASH+f"""float2 p=float2(UV.x,1-UV.y)/.3048-float2({cx},{cy}); float r=length(p); float A=6.2831853/27; float a=atan2(p.y,p.x)-0.253073; float s=floor(a/A); float am=(s+.5)*A; float da=a-am;
float2 l=float2(r*sin(da),r*cos(da)); float edge=r*sin(max(0,A*.5-abs(da))); float hw=1.05*{pink}; bool band=edge<hw; float fw=max(max(length(ddx(p)),length(ddy(p))),1e-4);
float cw=2.0, sl=3.5; float d,id1,id2;
if(band){{ float y=l.y/3.0+(l.x>0?.0:.0); id1=floor(y); id2=900+s; float f=frac(y); d=min(min(f,1-f)*3.0,hw-edge); }}
else {{ float y=l.y/cw; id1=floor(y); float x=l.x/sl+frac(id1*.5)+.13*sin(id1*4.1+s); id2=floor(x); float f=frac(y),g=frac(x); d=min(min(f,1-f)*cw,min(g,1-g)*sl); if({pink}>.5) d=min(d,edge-hw); }}
float3 h=q_.h(float3(id1*3.1+400,id2*5.7+300,s*11.3+77)); float w=.018; float j=saturate((w-d)/fw+.5)*saturate(2.6*w/fw);
float3 grey=lerp(float3(.40,.392,.375),float3(.62,.61,.585),h.x); grey=lerp(grey,float3(.52,.475,.44),step(.86,h.y)*.7); float3 rose=lerp(float3(.40,.235,.19),float3(.53,.33,.275),h.x);
float dirt=G2.g; float3 c=(band?rose:grey)*(.47+.50*Gr)*(.80+.34*G1.r)*(1-.22*saturate(dirt*1.5-.55)); c=lerp(c,c*.33,j);
Ro=saturate(lerp(.36+.24*h.z+.22*(dirt-.5)-.10*(Gr-.6),.85,j)); float near_=saturate(1.4-fw*14); No=normalize(float3((h.xy-.5)*.012+GN.xy*.35*near_,1)); return c;""",
      dict(UV=(uv(m),""),Gr=(tex(m,"Granite",.75),"R"),GN=(tex(m,"Granite_N",.75),"RGB"),G1=(tex(m,"Grunge",23),"RGB"),G2=(tex(m,"Grunge",6.7),"RGB")),OUT)
    wire(m,e); scalar(m,0,MP.MP_METALLIC); M[n]=m
FX,FY=209.555,160.36; paving("PlazaPaving",FX,FY,1); paving("RingPaving",0,0,0)
# ---------- cut stone / slabs: per-slab tone, joints that stay thin, offset texture per slab
def slabs(n,c,t,size,sx,sy,rough,var=.12,joint=.004,bond=0,jd=.45,nk=.6,grime=.25):
    m=new(n); u=custom(m,HASH+f"float2 p=UV/float2({sx},{sy}); p.x+=frac(floor(p.y)*.5)*{bond}; float3 h=q_.h(float3(floor(p)+500,7)); return UV/{size}+h.xy*3.7;",dict(UV=(uv(m),"")),(),CO.CMOT_FLOAT2)
    e=custom(m,HASH+f"""float2 p=UV/float2({sx},{sy}); p.x+=frac(floor(p.y)*.5)*{bond}; float3 h=q_.h(float3(floor(p)+500,7)); float2 f=min(frac(p),1-frac(p))*float2({sx},{sy}); float d=min(f.x,f.y); float fw=max(max(length(ddx(UV)),length(ddy(UV))),1e-5);
float j=saturate(({joint}-d)/fw+.5)*saturate(2.6*{joint}/fw); float3 c=X*float3({c[0]},{c[1]},{c[2]})*(1+(h.x-.5)*{var}*2)*(1-{grime}*saturate(G.r*1.5-.5)); Ro=saturate(lerp({rough}+(h.y-.5)*.08+(G.g-.5)*.15,.8,j)); No=normalize(float3(N.xy*{nk}+(h.xy-.5)*.006,1)); return lerp(c,c*{jd},j);""",
      dict(UV=(uv(m),""),X=(samp(m,t,u),"RGB"),N=(samp(m,("Concrete" if t=="Marble" else t)+"_N",u),"RGB"),G=(tex(m,"Grunge",9),"RGB")),OUT)
    wire(m,e); scalar(m,0,MP.MP_METALLIC); M[n]=m
slabs("PlazaStone",(.72,.70,.66),"Granite",.9,1.52,.914,.55,.1,.004,.5); slabs("PlanterStone",(.70,.69,.665),"Granite",.6,1.83,9.7,.42,.04,.004); slabs("Sidewalk",(.47,.465,.445),"Concrete",3.1,1.524,1.524,.8,.12,.007,0,.4)
slabs("Curb",(.42,.415,.40),"Granite",.8,1.83,50,.7,.1,.006); slabs("RedGranite",(.44,.205,.16),"Granite",.7,1.5,1.0,.3,.08,.003); slabs("DarkGranite",(.055,.055,.058),"Granite",.7,1.52,1.52,.1,.08,.003,0,.4,.12,.1); slabs("RedMarble",(.46,.105,.06),"Marble",1.7,1.22,2.2,.10,.05,.0025,0,.75,.05,.10)
slabs("LobbyFloor",(.70,.68,.64),"Marble",2.3,.762,.762,.14,.07,.0025,0,.6,.05,.08); slabs("Marble",(.86,.855,.84),"Marble",4.6,.914,2.44,.13,.05,.0025,0,.55,.03,.04); slabs("CeilingPanel",(.78,.775,.75),"Concrete",3,1.524,1.524,.8,.02,.006,0,.6,.2,.05)
slabs("Soffit",(.66,.65,.62),"Concrete",3,3,3,.8,.02,.004,0,.7,.2,.07); slabs("InteriorWall",(.74,.73,.70),"Concrete",3,3,3,.7,.04,.004,0,.6,.3,.06); slabs("RoofGravel",(.46,.44,.41),"Asphalt",4,60,60,.95)
m=new("HotelMarble"); u=custom(m,HASH+"float2 p=UV/.61; float3 h=q_.h(float3(floor(p)+500,7)); return UV/2.1+h.xy*3.7;",dict(UV=(uv(m),"")),(),CO.CMOT_FLOAT2)
e=custom(m,HASH+"""float2 p=UV/.61; float3 h=q_.h(float3(floor(p)+500,7)); float2 f=min(frac(p),1-frac(p)); float d=min(f.x,f.y); float fw=max(max(length(ddx(p)),length(ddy(p))),1e-5); float j=saturate((.004-d)/fw+.5)*saturate(.0104/fw); float2 g=floor(p+.5); float dia=saturate((.13-(f.x+f.y))/fw+.5)*step(.5,frac((g.x+g.y)*.5+.25)*1.0);
Ro=saturate(.13+(h.y-.5)*.05+j*.5); No=normalize(float3((h.xy-.5)*.005,1)); float3 c=X*float3(.80,.665,.575)*(1+(h.x-.5)*.10); c=lerp(c,float3(.03,.027,.025),dia); return lerp(c,c*.6,j);""",dict(UV=(uv(m),""),X=(samp(m,"Marble",u),"RGB")),OUT); wire(m,e); scalar(m,0,MP.MP_METALLIC); M["HotelMarble"]=m
slabs("StairStone",(.10,.115,.11),"Granite",.7,3,3,.22,.04,.002,0,.6,.1,.05)
m=new("HotelCarpet"); e=custom(m,"""float2 p=UV/.62; float2 q=frac(p)-.5; float r=length(q); float2 a=abs(frac(p+.5)-.5); float s=smoothstep(.02,0,abs(r-.36)-.018)+smoothstep(.02,0,abs(r-.20)-.03)+smoothstep(.02,0,a.x+a.y-.16); float d=smoothstep(.02,0,abs(q.x*q.y)-.004)*step(r,.34); Ro=.95; No=float3(0,0,1); float3 c=lerp(float3(.17,.028,.032),float3(.40,.255,.11),saturate(s)*.8); c=lerp(c,float3(.03,.06,.075),d*.7); return c*(.8+.4*G.r);""",dict(UV=(uv(m),""),G=(tex(m,"Concrete",.3),"RGB")),OUT); wire(m,e); scalar(m,0,MP.MP_METALLIC); M["HotelCarpet"]=m
for n_,k_ in (("HotelWood",1.0),("HotelDoor",.62)):
    m=new(n_); e=custom(m,f"""Ro=.24+.12*A.g; No=float3(0,0,1); return lerp(float3(.13,.052,.022),float3(.34,.165,.075),saturate(A.r*.8+B.g*.45-.1))*{k_};""",dict(A=(samp(m,"Grunge",ex(m,"TextureCoordinate",u_tiling=2.6,v_tiling=.14)),"RGB"),B=(samp(m,"Metal",ex(m,"TextureCoordinate",u_tiling=6,v_tiling=.4)),"RGB")),OUT); wire(m,e); scalar(m,0,MP.MP_METALLIC); M[n_]=m
# ---------- roads
m=new("Asphalt"); e=custom(m,"""float3 c=X*.075*(.75+.6*G.r)*(1-.45*C.b*smoothstep(.25,.75,G.g)*.5)*(1+.25*saturate(C.r*2-1.1)); Ro=saturate(.93-.18*G.g); No=normalize(float3(N.xy*.8,1)); return c;""",dict(X=(tex(m,"Asphalt",1.6),"RGB"),N=(tex(m,"Asphalt_N",1.6),"RGB"),G=(tex(m,"Grunge",21),"RGB"),C=(tex(m,"Grunge",8.3),"RGB")),OUT); wire(m,e); M["Asphalt"]=m
def flat(n,c,rough,metallic=0,grunge=.3):
    m=new(n); e=custom(m,f"return float3({c[0]},{c[1]},{c[2]})*(1-{grunge}*G.g);",dict(G=(tex(m,"Grunge",2.5),"RGB"))); prop(e,"",MP.MP_BASE_COLOR); scalar(m,rough,MP.MP_ROUGHNESS); scalar(m,metallic,MP.MP_METALLIC); M[n]=m; return m
for n,c,r in (("Louvre",(.035,.034,.033),.55),("HotelCeiling",(.80,.79,.76),.85),("HotelWall",(.80,.77,.71),.6),("FrameWhite",(.76,.76,.74),.35),("PianoBlack",(.006,.006,.007),.06),("FabricTeal",(.035,.105,.115),.9),("FabricRose",(.36,.17,.13),.9),("SignRed",(.50,.015,.02),.3),("SignWhite",(.8,.78,.70),.4),("FabricRed",(.42,.022,.022),.85),("FabricWhite",(.74,.73,.70),.85),("FabricBlue",(.018,.035,.16),.85),("ChairGreen",(.025,.06,.045),.35),("SpeakerGrille",(.03,.03,.03),.7),("PigeonGrey",(.20,.21,.235),.7),("PigeonDark",(.075,.08,.095),.5),("AntennaWhite",(.78,.78,.78),.45),("AntennaRed",(.5,.06,.03),.45),("PaintWhite",(.72,.72,.70),.7),("PaintYellow",(.65,.42,.05),.7),("FarGround",(.13,.13,.125),.9),("Joint",(.012,.012,.012),.8),("Soil",(.05,.035,.022),.95),("PylonWhite",(.72,.72,.70),.35),("PylonDark",(.035,.03,.03),.2),("PylonRed",(.55,.03,.03),.4),("SignalYellow",(.80,.45,.02),.4),("LensRed",(.35,.01,.01),.15),("LensAmber",(.3,.14,.01),.15),("LensOff",(.05,.05,.05),.3)): flat(n,c,r,0,.5 if n in("PaintWhite","PaintYellow") else .05 if n[:5]=="Hotel" else .2)
# ---------- see-through glass
for n,c,o in (("LobbyGlass",(.010,.013,.012),.26),("ShopGlass",(.012,.018,.017),.20),("SkyGlass",(.010,.014,.015),.07)):
    m=new(n); m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("translucency_lighting_mode",unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.set_editor_property("two_sided",True); m.set_editor_property("screen_space_reflections",True)
    f=ex(m,"Fresnel",exponent=4.0,base_reflect_fraction=.05); a=custom(m,f"return saturate({o}+.7*F);",dict(F=(f,"")),(),F1); prop(a,"",MP.MP_OPACITY); prop(col(m,c),"",MP.MP_BASE_COLOR); scalar(m,.03,MP.MP_ROUGHNESS); scalar(m,1,MP.MP_SPECULAR); M[n]=m
# ---------- fountain: water runs outward from the centre, white where it falls, a thin clear film near the rim
m=new("Water"); tm=ex(m,"Time")
def polar(k,l,v): return custom(m,f"float2 p=float2(UV.x,1-UV.y)/.3048; return float2(atan2(p.x,-p.y)/6.2831853*{k},length(p)/{l}-T*{v});",dict(UV=(uv(m),""),T=(tm,"")),(),CO.CMOT_FLOAT2)
e=custom(m,"""float r=length(float2(UV.x,1-UV.y))/.3048; float fall=smoothstep(9.8,12.5,r)*(1-smoothstep(21,24,r)); float splash=smoothstep(16,21,r)*(1-smoothstep(23,34,r)); float film=smoothstep(30,40,r);
float streak=A.g; float lace=smoothstep(.52,.62,B.g)*smoothstep(.38,.55,A.r); float foam=saturate(fall*(.08+.85*smoothstep(.42,.72,streak))+splash*(.22*smoothstep(.5,.8,B.r)+.95*lace)+.22*lace*(1-film)); 
float k=lerp(.9,.30,film); No=normalize(float3((N1.xy+N2.xy)*k,1)); Ro=lerp(.05,.55,foam); return lerp(float3(.012,.014,.016)*(.7+Gr*.6),float3(.60,.63,.65),foam);""",
 dict(UV=(uv(m),""),A=(samp(m,"Grunge",polar(16,40,.10)),"RGB"),B=(samp(m,"Grunge",polar(9,22,.07)),"RGB"),N1=(samp(m,"Water_N",polar(14,13,.16)),"RGB"),N2=(samp(m,"Water_N",polar(9,21,.11)),"RGB"),Gr=(tex(m,"Granite",.7),"R")),OUT); wire(m,e); M["Water"]=m
# ---------- plants
def leafy(n,t,k,sub,size=1):
    m=new(n); m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided",True); m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); m.set_editor_property("opacity_mask_clip_value",.35)
    c=custom(m,f"Su=X*VC*{sub}; return saturate(X*VC*{k});",dict(X=(tex(m,t,size),"RGB"),VC=(ex(m,"VertexColor"),"")),(("Su",F3),)); prop(c,"",MP.MP_BASE_COLOR); prop(c,"Su",MP.MP_SUBSURFACE_COLOR); prop(tex(m,t+"_M",size),"R",MP.MP_OPACITY_MASK); scalar(m,.55,MP.MP_ROUGHNESS); scalar(m,.3,MP.MP_SPECULAR); M[n]=m
leafy("Leaves","Leaf",1.05,.8); leafy("PlantLeaf","Leaf",2.4,1.2); leafy("Blossom","Blossom",1.0,.5)
m=new("Bark"); prop(custom(m,"return X*float3(.20,.165,.13);",dict(X=(tex(m,"Bark",.8),"RGB"))),"",MP.MP_BASE_COLOR); prop(tex(m,"Bark_N",.8),"RGB",MP.MP_NORMAL); scalar(m,.9,MP.MP_ROUGHNESS); M["Bark"]=m
# ---------- lights and shades
def glow(n,c,day,night): m=new(n); prop(col(m,c),"",MP.MP_BASE_COLOR); prop(custom(m,f"return lerp(float3({day[0]},{day[1]},{day[2]}),float3({night[0]},{night[1]},{night[2]}),N);",dict(N=hour(m))),"",MP.MP_EMISSIVE_COLOR); scalar(m,.4,MP.MP_ROUGHNESS); M[n]=m
glow("LightPanel",(.9,.9,.88),(2600,2500,2350),(190,175,145)); glow("Chandelier",(.8,.75,.6),(5200,4850,4200),(330,265,165)); glow("LampGlow",(.8,.8,.76),(0,0,0),(1500,860,330)); glow("SconceGlow",(.85,.75,.58),(2400,1900,1150),(170,118,62)); glow("HotelDownlight",(.9,.88,.8),(5200,4700,3700),(420,330,210)); glow("HotelGlowPanel",(.7,.6,.42),(700,540,320),(75,50,24)); glow("BeaconRed",(.5,.02,.02),(300,8,5),(2600,40,20)); glow("LensGreen",(.02,.25,.12),(60,900,420),(8,150,70))
m=new("LampShade"); prop(custom(m,"float2 g=abs(frac(UV*float2(24,24))-.5); float w=smoothstep(.30,.36,max(g.x,g.y)); Em=N*lerp(float3(95,56,24),float3(34,18,7),w); return lerp(float3(.20,.135,.10),float3(.42,.31,.235),w);",dict(UV=(uv(m),""),N=hour(m)),(("Em",F3),)),"",MP.MP_BASE_COLOR); LS=ML.get_material_property_input_node(m,MP.MP_BASE_COLOR); prop(LS,"Em",MP.MP_EMISSIVE_COLOR); scalar(m,.45,MP.MP_ROUGHNESS); M["LampShade"]=m
# a few stars: the sky over the city shows only the bright ones
m=new("Stars"); m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_ADDITIVE); m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property("two_sided",True); m.set_editor_property("use_translucency_vertex_fog",False)
prop(custom(m,HASH+"""float3 d=normalize(WP); float2 a=float2(atan2(d.y,d.x)*57.3*sqrt(saturate(1-d.z*d.z)),asin(d.z)*57.3)*.55; float2 i=floor(a); float3 h=q_.h(float3(i+300,5)); float r=length(frac(a)-.2-.6*h.xy); float s=step(.80,h.z)*smoothstep(.055,.015,r)*(.15+pow(frac(h.z*37),6)*1.6); return pow(N,3)*s*smoothstep(.08,.45,d.z)*2.2*lerp(float3(1,.85,.7),float3(.75,.87,1),h.x);""",dict(WP=wpos(m),N=hour(m))),"",MP.MP_EMISSIVE_COLOR); M["Stars"]=m
# ---------- surrounding buildings: recessed windows with sills, piers, floor bands, blinds and a shop level; different rhythm per building
for n,c,wf,hf,zone,share,lum in (("WFC",(.42,.33,.27),.62,.56,5,.95,30),("Dark",(.055,.055,.06),.86,.70,6,1.0,32),("Brick",(.30,.165,.115),.46,.52,1,.62,24),("Stone",(.46,.42,.35),.48,.55,2,.72,26)):
    m=new("Ctx"+n); e=custom(m,HASH+f"""float2 p=float2(UV.x+.0001,1-UV.y); float3 b=q_.h(VC*float3(611,523,401)+3); float cw=lerp(1.5,2.7,b.x), fh=3.96; p.x*=cw; float2 q=p/float2(cw,fh); float2 i=floor(q), f=frac(q); float fw=max(max(length(ddx(p)),length(ddy(p))),1e-4); float2 aa=fw/float2(cw,fh);
float2 lo=float2((1-{wf})*.5,.24), hi=float2((1+{wf})*.5,.24+{hf}); float2 k2=saturate((f-lo)/aa+.5)*saturate((hi-f)/aa+.5); float win=k2.x*k2.y; float2 g=(f-lo)/(hi-lo); float3 h=q_.h(float3(i+300,b.y*90));
float shade=1-.65*smoothstep(.80,.92,g.y)-.25*smoothstep(.9,1,1-g.x); float frame=max(step(abs(g.y-.5),.025),step(abs(g.x-.5),.02)); float drop=h.x<.4?0:h.y*.8; float bl=step(1-drop,g.y);
float3 glass=lerp(float3(.02,.024,.028)*(.6+h.z),float3(.30,.28,.24),bl*.8); glass=lerp(glass,float3({c[0]},{c[1]},{c[2]})*.5,frame*.8)*shade;
float3 wall=float3({c[0]},{c[1]},{c[2]})*(.72+.5*b.z)*(.82+.3*G.r)*(1-.25*G.g); float band=saturate((.03-abs(f.y-.2))/aa.y+.5); wall*=1+.25*band; wall*=1-.3*step(frac(i.x/4+.01),.2)*step(f.x,.10); float cor=step(frac((i.y+1)/lerp(6,12,b.y)),.09); wall*=1+.14*cor;
float occ=q_.h(float3(floor((i.x+b.z*7)/{zone}),i.y*3.1+b.x*77,b.y*50+9)).x; float lit=step(occ,Lt*{share})*step(.12,h.z); float tn=step(.5,b.x*.6+h.x*.4); Em=N*lit*win*shade*(1-frame*.7)*(bl>.5?.5:1)*lerp(float3(1,.72,.38),float3(1,.93,.74),tn)*{lum}*(.6+.7*h.y); float shop=step(i.y,0)*step(abs(g.y-.5),.5)*N; Em+=shop*win*step(.35,h.x)*float3(1,.78,.48)*55; float avg={wf}*{hf}; float far_=saturate(max(aa.x,aa.y)*1.6-.6); win=lerp(win,avg,far_); Ro=lerp(.85,.12,win); No=float3(0,0,1); return lerp(wall,glass,win);""",dict(UV=(uv(m),""),VC=(ex(m,"VertexColor"),""),G=(tex(m,"Grunge",31),"RGB"),N=hour(m),Lt=hour(m,"Lit")),OUT+(("Em",F3),)); wire(m,e,True,True); M["Ctx"+n]=m
# ---------- upper floors (v0.7)
for n,c,r,mt_ in [('OfficeWall', (0.74, 0.73, 0.69), 0.75, 0), ('OfficeLaminate', (0.44, 0.42, 0.38), 0.4, 0), ('Cubicle', (0.28, 0.31, 0.34), 0.92, 0), ('Putty', (0.56, 0.53, 0.45), 0.5, 0), ('PuttyDark', (0.34, 0.32, 0.27), 0.5, 0), ('WhiteMetal', (0.74, 0.74, 0.73), 0.32, 0), ('DeckTeal', (0.05, 0.2, 0.22), 0.5, 0), ('DeckBlue', (0.2, 0.26, 0.32), 0.6, 0), ('DeckBench', (0.33, 0.34, 0.35), 0.55, 0), ('ParkGreen', (0.055, 0.15, 0.045), 0.92, 0), ('SubwaySteel', (0.52, 0.53, 0.55), 0.3, 0.9), ('ModelWater', (0.03, 0.085, 0.12), 0.12, 0), ('RoofTan', (0.45, 0.36, 0.26), 0.9, 0), ('RustMetal', (0.25, 0.12, 0.075), 0.7, 0), ('FacetWhite', (0.8, 0.79, 0.77), 0.7, 0), ('DeepBlue', (0.012, 0.03, 0.13), 0.5, 0), ('DuskBrown', (0.055, 0.036, 0.028), 0.8, 0), ('CopperRing', (0.58, 0.3, 0.16), 0.3, 1), ('Leather', (0.13, 0.055, 0.03), 0.45, 0), ('Mauve', (0.26, 0.15, 0.19), 0.85, 0), ('Linen', (0.8, 0.79, 0.76), 0.85, 0), ('FlowerYellow', (0.75, 0.5, 0.04), 0.6, 0)]: flat(n,c,r,mt_,.12)
glow("GreenGlobe",(.3,.6,.35),(500,1500,640),(40,120,52))
def special(n,body,tx_=None,em=False,vc=False):
    m=new(n); I=dict(UV=(uv(m),"")); 
    if tx_: I["G"]=(tex(m,*tx_),"RGB")
    if em: I["N"]=hour(m)
    if vc: I["VC"]=(ex(m,"VertexColor"),"")
    e=custom(m,HASH+"float2 P=float2(UV.x,1-UV.y); float3 No=float3(0,0,1); "+body,I,(("Ro",F1),)+((("Em",F3),) if em else ())); prop(e,"",MP.MP_BASE_COLOR); prop(e,"Ro",MP.MP_ROUGHNESS); 
    if em: prop(e,"Em",MP.MP_EMISSIVE_COLOR)
    scalar(m,0,MP.MP_METALLIC); M[n]=m
CELL="float2 g=P/.6096; float2 f=abs(frac(g)-.5); float fw=max(max(length(ddx(g)),length(ddy(g))),1e-4); float li=saturate((max(f.x,f.y)-.485)/fw+.5)*saturate(.03/fw); float2 c=floor(g); float px=c.x-4*floor(c.x/4),py=c.y-3*floor(c.y/3); float on=step(px,1.5)*step(py,.5); float2 q=float2(frac((c.x-px+2*0)/2)*0+(px+frac(g.x))/2,frac(g.y)); "
special("OfficeCeiling",CELL+"float lv=on*(.75+.25*step(.12,abs(q.y-.5)))*saturate((.49-abs(q.x-.5))*40); Ro=.85; Em=lv*lerp(float3(2100,2050,1850),float3(240,228,195),N); return lerp(float3(.72,.715,.69)*(.9+.2*G.r),float3(.35,.35,.34),li);",("Concrete",.6),True)
special("OfficeCarpet","float2 c=floor(P/.6096); float3 h=q_.h(float3(c+300,3)); Ro=.95; return float3(.115,.135,.155)*(.8+.35*h.x)*(.65+.7*G.r);",("Concrete",.3))
special("DiningCarpet","float2 p=P/.9; float2 q=frac(p)-.5; float a=smoothstep(.03,0,abs(length(q)-.38)-.025),b=smoothstep(.03,0,abs(q.x+q.y)-.03)+smoothstep(.03,0,abs(q.x-q.y)-.03); float3 c=lerp(float3(.10,.045,.075),float3(.30,.19,.11),saturate(a+b*.5)*.55); Ro=.95; return c*(.7+.6*G.r);",("Concrete",.3))
special("DeckGrey","float2 g=P/.6096; float2 f=abs(frac(g)-.5); float fw=max(length(fwidth(g)),1e-4); float li=saturate((max(f.x,f.y)-.494)/fw+.5)*saturate(.012/fw); float3 h=q_.h(float3(floor(g)+300,9)); Ro=.16+.08*h.x; return float3(.22,.225,.23)*(.85+.3*h.y)*(.8+.4*G.r)*(1-.4*li);",("Granite",.7))
special("BarTerrazzo","float2 g=P/1.2; float2 i=floor(g),f=frac(g)-.5; float fw=max(length(fwidth(g)),1e-4); float k=max(abs(f.x),abs(f.y)); float r=frac(k*4.); float t=step(.5,frac((i.x+i.y)*.5+.25)); float s=saturate((abs(r-.5)-.25)/(fw*4)+.5); float gap=step(abs(t>.5?f.x:f.y),.05)*step(k,.42); s=lerp(s,1-s,gap); Ro=.2; return lerp(float3(.56,.50,.40),float3(.12,.06,.045),s)*(.75+.4*G.r);",("Granite",.5))
special("ScreenGlow","float r=frac(VC.r*37.3); float3 c=r<.34?float3(.05,.12,.42):(r<.6?float3(.45,.46,.44):(r<.8?float3(.03,.30,.10):float3(.38,.25,.04))); float2 l=P/.022; float w=step(.42,frac(l.y))*step(q_.h(float3(floor(l.x*.4)+300,floor(l.y)+300,VC.g*99)).x,.5); w*=saturate(1.4-length(fwidth(l))); Ro=.12; Em=(c+w*float3(.30,.32,.28))*lerp(620,95,N); return float3(.02,.02,.02);",None,True,True)
special("TickerBoard","float2 g=P/.045; float2 i=floor(g),f=frac(g)-.5; float2 ch=floor(i/float2(6,9)); float3 h=q_.h(float3(ch+300,4)); float3 d=q_.h(float3(i+300,8)); float2 in_=i-ch*float2(6,9); float on=step(in_.x,4.5)*step(in_.y,6.5)*step(d.x,.52)*step(.14,h.x); float3 c=h.y<.45?float3(.1,1,.2):(h.y<.75?float3(1,.6,.08):float3(1,.1,.05)); float aa=saturate(1.5-length(fwidth(g))); Ro=.3; Em=c*on*lerp(.35,smoothstep(.5,.3,length(f)),aa)*lerp(1300,240,N); return float3(.015,.015,.015);",None,True)
# ---------- snow lies on level ground outside the towers: scanned grain, soft drifts, trodden paths with foot prints, a few glints; thin where people walk and cars drive
def snowy(n,k,walk=.45,M_=None):
    m=(M_ or M)[n]; Q=lambda p:(ML.get_material_property_input_node(m,p),ML.get_material_property_input_node_output_name(m,p)); b,bo=Q(MP.MP_BASE_COLOR); r,ro=Q(MP.MP_ROUGHNESS); nn,no=Q(MP.MP_NORMAL)
    if nn is None: nn,no=ex(m,"Constant3Vector",constant=unreal.LinearColor(0,0,1,1)),""
    P=wpos(m); W2=lambda c:custom(m,"return "+c+";",dict(WP=P),(),CO.CMOT_FLOAT2); g=lambda d:(samp(m,"Grunge",W2(f"WP.xy/{d*100}")),"RGB")
    e=custom(m,HASH+f"""float up=smoothstep(.35,.85,N.z); float2 a=abs(WP.xy-float2(-3477,-5164)), b=abs(WP.xy-float2(3477,5164)); float tw=(max(a.x,a.y)<3140||max(b.x,b.y)<3140)?step(41600,WP.z):1; float n=G1.g*.6+G2.g*.4; float tr=smoothstep(.36,.60,n); float path=1-smoothstep(.40,.56,n); float d=length(WP-Cam)/100; float nr=saturate(1.6-d/14);
float cov0=S*up*tw*{k}*lerp({walk},1,tr); float cov=saturate(cov0*(.80+.40*X.g*4*.5+.25*(G3.r-.5))); float press=path*{1 if walk<.6 else 0};
Ro=lerp(R,lerp(.80,.52,press*.6),cov); float3 gl=q_.h(float3(floor(WP.xy/.55)+300,7)); float spark=step(.9965,gl.x)*nr*(1-press);
float2 sn=(X2.xy*.9+X3.xy*.7)*saturate(1.5-d/40); sn=lerp(sn,FN.xy*1.5*saturate(1.5-d/25)+sn*.5,press); No=normalize(lerp(Nb,float3(sn,1),saturate(cov*1.2)));
float3 c=float3(.80,.835,.885)*(.90+.10*G3.g)*lerp(1,saturate(X.g*4),.5); c=lerp(c,c*float3(.80,.80,.80)*lerp(.72,1,saturate(FC.g*4.2)),press*.8); Ro=lerp(Ro,.12,spark*cov); c+=spark*.2; return lerp(C*lerp(1,.62,S*up*tw*.8*(1-cov)),c,cov);""",
      dict(C=(b,bo),R=(r,ro),Nb=(nn,no),N=(ex(m,"VertexNormalWS"),""),WP=P,Cam=(ex(m,"CameraPositionWS"),""),S=hour(m,"Snow"),G1=g(17.),G2=g(4.1),G3=g(.9),X=(samp(m,"Sc_Snow006",W2("WP.xy/210.")),"RGB"),X2=(samp(m,"Sc_Snow006_N",W2("WP.xy/210.")),"RGB"),X3=(samp(m,"Sc_Snow006_N",W2("float2(WP.x*.8-WP.y*.6,WP.x*.6+WP.y*.8)/760.")),"RGB"),FN=(samp(m,"Sc_Footsteps004_N",W2("float2(WP.x*.92-WP.y*.39,WP.x*.39+WP.y*.92)/230.")),"RGB"),FC=(samp(m,"Sc_Footsteps004",W2("float2(WP.x*.92-WP.y*.39,WP.x*.39+WP.y*.92)/230.")),"RGB")),(("Ro",F1),("No",F3)))
    prop(e,"",MP.MP_BASE_COLOR); prop(e,"Ro",MP.MP_ROUGHNESS); prop(e,"No",MP.MP_NORMAL)
# ---------- end of snow
for n_,k_,w_ in (("PlazaPaving",.95,.35),("RingPaving",.95,.4),("PlazaStone",.95,.5),("PlanterStone",.97,.9),("Sidewalk",.9,.3),("Curb",.9,.5),("RedGranite",.97,.9),("Asphalt",.75,.12),("RoofGravel",1,.9),("Soil",.95,.8),("Bark",.6,.6),("Leaves",.55,.5),("RustMetal",.95,.9)): snowy(n_,k_,w_)
for m in M.values(): ML.recompile_material(m)
