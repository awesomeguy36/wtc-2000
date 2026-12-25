# Rooms of 4, 5 and 6 WTC, made by WTC Helper (helper/ready, read only). Their FBX files are used as they are; placements and lamps join ours.
import shutil
_C=json.load(open(HRDY+"/common-v1/meshes.json")); _hw=[]
def helper_mesh(n,src,info,free=False):
    f=os.path.join(src,"meshes",n+".fbx"); h=hashlib.md5(open(f,"rb").read()).hexdigest(); col=info["collision"]!="none" and not free
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); new=[o for o in bpy.data.objects if o not in old]; me=[o for o in new if o.type=="MESH"]
    if len(me)>1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in me: o.select_set(True)
        bpy.context.view_layer.objects.active=me[0]; bpy.ops.object.join()
    o=me[0]; o.parent=None; o.data.transform(o.matrix_world); o.matrix_world.identity(); o.name=n; o.data.name=n
    for x in new:
        try:
            if x!=o: bpy.data.objects.remove(x)
        except ReferenceError: pass
    for i,m in enumerate(o.data.materials):                 # Blender numbers names it already knows (HP_Alu.001)
        k=m.name.rsplit(".",1); 
        if len(k)==2 and k[1].isdigit(): o.data.materials[i]=mat(k[0])
    if "Col" not in o.data.color_attributes: o.data.color_attributes.new("Col","BYTE_COLOR","CORNER")
    STATS[n]=dict(hash=h,tris=sum(len(p.vertices)-2 for p in o.data.polygons),collide=col,maxd=round(info["draw_distance_m"]*100),seed=False,mats=[m.name for m in o.data.materials],helper=True); shutil.copyfile(f,os.path.join(OUT,n+".fbx"))
    if info["collision"]=="box": v=[c.co for c in o.data.vertices]; STATS[n]["box"]=[round(g(q[k] for q in v),3) for g in (min,max) for k in range(3)]
def carve(n,x,ys,z,sg):                                      # doorways for our elevators in a wall of a room; the mesh is exported again
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data)
    for co,no in [((0,(y+s*DW2)*FT,0),(0,1,0)) for y in ys for s in (1,-1)]+[((0,0,(z+DH)*FT),(0,0,1))]:
        g=[f for f in bm.faces if any(abs(v.co.x/FT-x)<.5 for v in f.verts)]; bmesh.ops.bisect_plane(bm,geom=list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})+g,plane_co=co,plane_no=no,dist=1e-5)
    kill=[f for f in bm.faces if all(abs(v.co.x/FT-x)<.5 for v in f.verts) and (c:=f.calc_center_median()/FT) and c.z<z+DH-.01 and any(abs(c.y-y)<DW2-.01 for y in ys)]; print("RESULT doorway",n,len(kill)); bmesh.ops.delete(bm,geom=kill,context="FACES"); bm.to_mesh(o.data); bm.free(); STATS[n]["hash"]+="lift2"; STATS[n]["export"]=True
LIFT4={"SM_H4_LiftLobby":(443.78,(-162.,-154.8,-147.6),22.,0),"SM_H4_TradingFloorEntrance":(514.78,(-206.,-198.,-191.),112.,1)}
_seen=set(); FARHQ=dict(tower_viewer=110,dining_table4=55,dining_table6=55,cubicle=55,lateral_row3=55,file_cabinet=45,exec_desk=45,steel_desk=45)
SWAP={i["replaces"]:n for n,i in HQI.items() if i.get("replaces")}      # newer models of the same size for the rooms of 4, 5 and 6 WTC
SWAP.pop("SM_HP_monitor_win",None)
def hqmesh(n):
    if n in _seen: return
    _seen.add(n); i=HQI[n]; helper_mesh(n,HQD[n],i); q=STATS[n]; k=next((v for w,v in FARHQ.items() if w in n),32); q["maxd"]=k*100
    if i.get("lod1"): helper_mesh(i["lod1"],HQD[n],dict(i,collision="none")); STATS[i["lod1"]]["maxd"]=k*100
for w in "456":
    D=f"{HRDY}/wtc{w}-v2"; D=D if os.path.exists(D+"/placements.json") else D[:-1]+"1"
    for n,i in json.load(open(D+"/meshes.json")).items(): helper_mesh(n,D,i); place(n)
    for p in json.load(open(D+"/placements.json")):
        if p["mesh"][6:]=="lift_doors" and any(abs(p["x"]/FT-x)<.5 and min(abs(p["y"]/FT-y) for y in ys)<.5 and abs(p["z"]/FT-z)<1 for x,ys,z,_ in LIFT4.values()): continue
        if p["mesh"] in SWAP: p=dict(p,mesh=SWAP[p["mesh"]]); hqmesh(p["mesh"])
        if p["mesh"] in HQI: hqmesh(p["mesh"])
        if p["mesh"] not in _seen: _seen.add(p["mesh"]); helper_mesh(p["mesh"],HRDY+"/common-v1",_C[p["mesh"]])
        PL.append(dict(mesh=p["mesh"],x=p["x"],y=p["y"],z=p["z"],yaw=p["yaw"],s=p["s"],**({} if p["collide"] else dict(nc=1))))
    for l in json.load(open(D+"/lamps.json")): LT.append(dict(k="room",p=(l["x"]/FT,l["y"]/FT,l["z"]/FT),lm=l["lumens"],r=l["radius_m"],c=l["color"]))
# visitor floor of 2 WTC: shop racks and food counters from the same furniture; the kinds are real, their places are ESTIMATES
def deck(n,x,y,yaw,dz=0,nc=False):
    n="SM_HP_"+n; n=SWAP.get(n,n)
    if n in HQI: hqmesh(n)
    elif n not in _seen: _seen.add(n); helper_mesh(n,HRDY+"/common-v1",_C[n])
    X,Y=L.up(2,x,y); PL.append(dict(mesh=n,x=X*FT,y=Y*FT,z=(L.FL[107]+2+dz)*FT,yaw=yaw+90,s=1,**(dict(nc=1) if nc else {})))
for i,x in enumerate(range(-65,-24,8)): deck(("rack_gifts","rack_snacks")[i%4==3],x,48,90); deck("rack_gifts" if i%3 else "book_table",x,53.5,90)
for y in (48.5,57.5): deck("wall_gifts",-70.9,y,0)
for x in (-63.5,-55): deck("pos",x,59.3,90,3.4,True)
for n,x in (("pastry_case",-46),("urns",-24.5),("fridge",-10),("counter_dark",-1.5),("pastry_case",26),("fridge",20),("donut_case",46),("espresso",38.5)):
    if n in ("urns","espresso"): deck("counter_dark",x,-51.6,-90); deck(n,x,-51.6,-90,3.63,True)
    else: deck(n,x,-51.6,-90)
for x in (-34,8): deck("counter_dark",x-3.2,-51.6,-90); deck("pos",x-3.2,-51.6,90,3.63,True)
for x in (-61,0,61): deck("bin",x,-61.9,0)
def bar1(n,x,y,yaw,dz=0,nc=False):                          # the bar on 107 of 1 WTC
    n="SM_HP_"+n; n=SWAP.get(n,n)
    if n in HQI: hqmesh(n)
    elif n not in _seen: _seen.add(n); helper_mesh(n,HRDY+"/common-v1",_C[n])
    X,Y=L.up(1,x,y); PL.append(dict(mesh=n,x=X*FT,y=Y*FT,z=(L.FL[107]+2+dz)*FT,yaw=yaw,s=1,**(dict(nc=1) if nc else {})))
for i,(x,y) in enumerate(LOUNGE):
    bar1("coffee_table_round_01",x,y,17*i)
    for k in range(4 if i%2 else 3): a=(90 if i%2 else 120)*k+25*i; bar1("mid_century_lounge_chair" if i%2 else "modern_arm_chair_01",x+3.9*math.cos(math.radians(a)),y+3.9*math.sin(math.radians(a)),a+180)
for y in (-36,-20,20,36,58,76):                              # lounge at the west windows
    bar1("coffee_table_round_01",-92,y,y); bar1("modern_arm_chair_01",-97,y,0); bar1("modern_arm_chair_01",-87,y,180)
for y in (-28,28,47,67,86): bar1("planter",-98.5,y,y)
for x,y in ((-21,-50),(-21,-99),(99,-50),(99,-99),(24,-49)): bar1("planter",x,y,30)
for n,tw,z0 in (("SM_Up_Fit96",1,L.FL[96]),("SM_Up_Fit100",1,L.FL[100]),("SM_Up_Banquet",1,L.FL[106]),("SM_Up_Windows",1,L.FL[107]),("SM_Up_Fit97",2,L.FL[97]),("SM_Up_Deck",2,L.FL[107]),("SM_Up_Roofdeck",2,L.DECK_TOP)):
    for m,x,y,z,yaw,nc in HQM.get(n,()): (hqmesh(m) if m in HQI else m[:6]!='SM_HP_' or m in _seen or (_seen.add(m),helper_mesh(m,HRDY+'/common-v1',_C[m]))); X,Y=L.up(tw,x,y); PL.append(dict(mesh=m,x=X*FT,y=Y*FT,z=(z0+z)*FT,yaw=yaw+(90 if tw==2 else 0),s=1,**(dict(nc=1) if nc else {})))
def stagemesh(n):
    if n in _seen or not STJ: return
    _seen.add(n); D_=HRDY+"/stage-v2"; i=json.load(open(D_+"/meshes.json"))[n]; helper_mesh(n,D_,i); STATS[n]["maxd"]=9000
    if i.get("lod1"): helper_mesh(i["lod1"],D_,dict(i,collision="none")); STATS[i["lod1"]]["maxd"]=9000
for k_ in ("@hotel1","@hotel2"):                              # the Marriott, in its own room frame
    for m,x,y,z,yaw,nc in HQM.get(k_,()):
        if m in HQI: hqmesh(m)
        elif m[:6]=="SM_HP_": m in _seen or (_seen.add(m),helper_mesh(m,HRDY+"/common-v1",_C[m]))
        else: stagemesh(m)
        X,Y=hw(x,y)
        if m in STATS: PL.append(dict(mesh=m,x=X*FT,y=Y*FT,z=z*FT,yaw=yaw+HYAW,s=1,**(dict(nc=1) if nc else {})))
for k_,q_ in HQM.items():                                     # pieces that belong to a mesh with several places, such as the lobby desks
    if k_[:4]!="@in:": continue
    for p in [p for p in PL if p["mesh"]==k_[4:]]:
        for m,x,y,z,yaw,nc in q_: hqmesh(m); u,v=loc(0,0,p["yaw"],x,y); PL.append(dict(mesh=m,x=p["x"]+u*FT,y=p["y"]+v*FT,z=p["z"]+z*FT,yaw=p["yaw"]+yaw,s=1,**(dict(nc=1) if nc else {})))
if STJ:
    _S=json.load(open(HRDY+"/stage-v2/meshes.json"))
    for p in STJ["placements"]:
        n=p["mesh"]
        if n not in _seen:
            _seen.add(n); i=_S.get(n) or HQI[n]; D_=HRDY+"/stage-v2" if n in _S else HQD[n]; helper_mesh(n,D_,i); big=max(i["size_m"])>2.2; STATS[n]["maxd"]=0 if big else 9000
            if i.get("lod1"): helper_mesh(i["lod1"],D_,dict(i,collision="none")); STATS[i["lod1"]]["maxd"]=STATS[n]["maxd"]
        PL.append(dict(mesh=n,x=p["x"],y=p["y"],z=p["z"],yaw=p["yaw"],s=p["s"],g="summer",**({} if p["collide"] else dict(nc=1))))
print("RESULT furniture",{n:len(q) for n,q in HQM.items() if q})
for n,(x,ys,z,st) in LIFT4.items():
    carve(n,x,ys,z,1)
    for y in ys: place("SM_LiftCab",x,y,z,180); CABS.append(dict(t=4,s=st,p=[round(x*FT,4),round(y*FT,4),round(z*FT,4)],yaw=180))
# landing halls below the escalators: their walls looked outwards, so one saw through them
for o in list(bpy.data.objects):
    if "EscalatorLanding" not in o.name or o.type!="MESH": continue
    bm=bmesh.new(); bm.from_mesh(o.data); c=[(min(v.co[k] for v in bm.verts)+max(v.co[k] for v in bm.verts))/2 for k in range(3)]; bm.normal_update()
    bad=[f for f in bm.faces if abs(f.normal.z)<.3 and sum(f.normal[k]*(c[k]-f.calc_center_median()[k]) for k in (0,1))<0]; bmesh.ops.reverse_faces(bm,faces=bad); n_=len(bad); bm.to_mesh(o.data); bm.free()
    if o.data.has_custom_normals: o.data.normals_split_custom_set([tuple(o.data.polygons[p.index].normal) for p in o.data.polygons for _ in p.loop_indices])
    for t_ in (.22,.72): x0_=min(v.co.x for v in o.data.vertices); x1_=max(v.co.x for v in o.data.vertices); LT.append(dict(k="room",p=((x0_+(x1_-x0_)*t_)/FT,c[1]/FT,4.9/FT),lm=26000,r=11,c=[1,.86,.70]))
    STATS[o.name]["hash"]+="in1"; STATS[o.name]["export"]=True; print("RESULT landing",o.name,"turned",n_)
# the hall of 6 WTC passes the edge of the plaza: opening in the edge wall and a stone shell with a door outside (ESTIMATE)
o=bpy.data.objects["SM_Plaza"]; bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); near=lambda f:abs(f.normal.x)>.8 and min(v.co.y for v in f.verts)<99.3 and max(v.co.y for v in f.verts)>102.5 and -72<f.calc_center_median().x<-68 and min(v.co.z for v in f.verts)<3
for co,no in (((0,99.36,0),(0,1,0)),((0,102.41,0),(0,1,0)),((0,0,5.94),(0,0,1))):
    g=[f for f in bm.faces if abs(f.normal.x)>.8 and -72<f.calc_center_median().x<-68 and min(v.co.y for v in f.verts)<102.5 and max(v.co.y for v in f.verts)>99.3 and min(v.co.z for v in f.verts)<3]; bmesh.ops.bisect_plane(bm,geom=list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})+g,plane_co=co,plane_no=no,dist=1e-5)
kill=[f for f in bm.faces if abs(f.normal.x)>.8 and -72<(c:=f.calc_center_median()).x<-68 and 99.3<c.y<102.45 and c.z<5.94]; print("RESULT plaza edge opening",len(kill)); bmesh.ops.delete(bm,geom=kill,context="FACES"); # deck stone inside the 6 WTC rooms (strip between the hole and the podium edge) would show through the carpet
_dk=lambda f,y0,y1:f.normal.z>.8 and abs(f.calc_center_median().z-6.706)<.12 and min(v.co.x for v in f.verts)<-69.2 and min(v.co.y for v in f.verts)<y1 and max(v.co.y for v in f.verts)>y0
n6=0
for y0,y1 in ((121.9,157.3),(97.2,109.1)):
    for co,no in (((-69.2,0,0),(1,0,0)),((0,y0,0),(0,1,0)),((0,y1,0),(0,1,0))):
        g=[f for f in bm.faces if _dk(f,y0,y1)]; bmesh.ops.bisect_plane(bm,geom=list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts})+g,plane_co=co,plane_no=no,dist=1e-5)
    kill=[f for f in bm.faces if f.normal.z>.8 and abs((c:=f.calc_center_median()).z-6.706)<.12 and -71.5<c.x<-69.2 and y0<c.y<y1]; n6+=len(kill); print("RESULT deck strip",y0,len(kill),[tuple(round(q,2) for q in f.calc_center_median()) for f in kill][:4]); bmesh.ops.delete(bm,geom=kill,context="FACES")
bm.to_mesh(o.data); bm.free(); STATS["SM_Plaza"]["hash"]+="open6b"; STATS["SM_Plaza"]["export"]=True
b=B(); b.box(-255.2,325.2,-.5,-228,336.8,20.2,"PlazaStone","E"); b.box(-255.32,328,0,-255.2,334,8,"DarkMetal","E"); b.out("SM_Landing6Shell"); place("SM_Landing6Shell")
print("RESULT helper rooms",len(_seen),"kinds of furniture")
