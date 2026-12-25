"""Rebuilds the level. Unchanged textures, materials and meshes are skipped by content hash (WTC_FULL=1 forces all)."""
import unreal, json, os, time, hashlib
R=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))).replace(chr(92),'/')+"/source"; t0=time.time()
HF=R+"/unreal/scripts/import_hashes.json"; OLD=json.load(open(HF)) if os.path.exists(HF) and not os.environ.get("WTC_FULL") else {}; HN={}
def changed(key,data): HN[key]=hashlib.md5(data).hexdigest(); return OLD.get(key)!=HN[key]
def fbytes(f):                                              # Blender stamps the time into each FBX, so geometry is hashed from a side file
    return open(f,"rb").read()
AT=unreal.AssetToolsHelpers.get_asset_tools(); EA=unreal.EditorAssetLibrary; ML=unreal.MaterialEditingLibrary; MP=unreal.MaterialProperty; CO=unreal.CustomMaterialOutputType
J=json.load(open(R+"/export/placements.json")); warn=unreal.log_warning
def task(f,dst,opt=None):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=dst; t.automated=True; t.replace_existing=True; t.save=False
    if opt: t.options=opt
    return t
# ---------- textures
MASK=("Leaf_M","Blossom_M","Metal","Grunge"); tx=[f for f in os.listdir(R+"/textures") if f.endswith(".png") and f not in("T_Facade.png","T_Paving.png","T_Paving_N.png","T_Marble_N.png")]
new_tx=[f for f in tx if changed("tex:"+f,fbytes(f"{R}/textures/{f}")) or not EA.does_asset_exist("/Game/Textures/"+f[:-4])]
AT.import_asset_tasks([task(f"{R}/textures/{f}","/Game/Textures") for f in new_tx]); T={}
for f in tx:
    n=f[:-4]; a=EA.load_asset("/Game/Textures/"+n); T[n]=a
    if f not in new_tx: continue
    if n.endswith("_N"): a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb",False)
    elif n[2:] in MASK: a.set_editor_property("srgb",False); a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_MASKS)
MATSRC=open(R+"/unreal/scripts/materials.py",encoding="utf-8").read()
if changed("materials",MATSRC.encode()): exec(compile(MATSRC,"materials.py","exec"))
else: M={a.split(".")[-1][2:]:EA.load_asset(a) for a in EA.list_assets("/Game/Materials") if "/M_" in a}
# ---------- city: its own textures, materials and meshes, so a change to the site does not touch them
CJ=json.load(open(R+"/export/city/meshes.json")) if os.path.exists(R+"/export/city/meshes.json") else {}
if CJ:
    ct=[n for n in ("CityGroundNear","CityGroundFar") if changed("tex:T_"+n,fbytes(f"{R}/export/city/T_{n}.png")) or not EA.does_asset_exist("/Game/Textures/T_"+n)]; AT.import_asset_tasks([task(f"{R}/export/city/T_{n}.png","/Game/Textures") for n in ct])
    for n in ("CityGroundNear","CityGroundFar"):
        T["T_"+n]=EA.load_asset("/Game/Textures/T_"+n)
        if n in ct: T["T_"+n].set_editor_property("max_texture_size",4096)
    CSRC=open(R+"/unreal/scripts/materials_city.py",encoding="utf-8").read(); have=all(EA.does_asset_exist("/Game/Materials/M_"+n) for n in ("CityWall","CityGroundNear","CityGroundFar"))
    if changed("materials_city",CSRC.encode()) or not have or ct: G_=dict(globals()); G_["M"]=M; exec(compile(MATSRC.split("# ---------- metal skins")[0].replace("F1,F3=CO.CMOT_FLOAT1,CO.CMOT_FLOAT3; M={}","F1,F3=CO.CMOT_FLOAT1,CO.CMOT_FLOAT3")+CSRC,"materials_city.py","exec"),G_)
    else: M.update({n:EA.load_asset("/Game/Materials/M_"+n) for n in ("CityWall","CityGroundNear","CityGroundFar")})
USRC=open(R+"/unreal/scripts/materials_upper.py",encoding="utf-8").read(); UN=("CopperRing","DuskBrown","AmberGlow","GreenGlobe","T_Sign_Building1","T_Sign_Building2","T_Sign_Building4","T_Sign_Building5","T_Sign_Building6","T_Sign_Transit","T_Sign_Red","T_Sign_ComplexMap","T_BannerA","T_BannerB","T_BannerXA","T_BannerXB","T_LobbyBannerA","T_LobbyBannerB","T_LobbyBannerC","T_LobbyBannerD","T_WovenPiece","T_Directory1","T_Directory2","LobbyMarble","Chrome","MatGrey","BlackWood","RibbonRed","OrnamentRed","LiftPanel","LobbyCarpet","Crystal","LiftLight","FestiveWarm","FestiveRed","FestiveGreen","FestiveBlue","StarGlow","FirNeedles","SnowFlake","Overcast","DeckPale","TileCream","TileWhite","NeighborRed","CreamLeather","PutTan","NeonRed","NeonGreen","MenuGlow","DeckCeiling","HotelSign")
if changed("materials_upper",USRC.encode()) or not all(EA.does_asset_exist("/Game/Materials/M_"+n) for n in UN): G_=dict(globals()); exec(compile(MATSRC.split("# ---------- metal skins")[0]+USRC,"materials_upper.py","exec"),G_); M.update(G_["UP"])
XSRC=open(R+"/unreal/scripts/materials_scans.py",encoding="utf-8").read(); XD=(XSRC+MATSRC+USRC+open(R+"/export/looks.json").read()+open(R+"/export/scans.json").read()).encode()
if changed("materials_scans",XD) or not EA.does_asset_exist("/Game/Materials/M_CityShop"): G_=dict(globals()); exec(compile(MATSRC.split("# ---------- metal skins")[0]+"# ---------- snow lies"+MATSRC.split("# ---------- snow lies")[1].split("# ---------- end of snow")[0]+"\n"+XSRC,"materials_scans.py","exec"),G_); M.update(G_["SM"])
for a in EA.list_assets("/Game/Materials"):                # rebuilt base materials start a new list, so take the unchanged others in again
    if "/M_" in a and a.split(".")[-1][2:] not in M: M[a.split(".")[-1][2:]]=EA.load_asset(a)
exec(compile(open(R+"/unreal/scripts/materials_rooms.py",encoding="utf-8").read(),"materials_rooms.py","exec"))
warn(f"WTCRESULT materials {len(M)} secs={time.time()-t0:.0f}")
# ---------- meshes
o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=False; o.import_materials=False; o.import_textures=False; o.import_animations=False; o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
d=o.static_mesh_import_data; d.combine_meshes=True; d.auto_generate_collision=False; d.generate_lightmap_u_vs=False; d.normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; d.vertex_color_import_option=unreal.VertexColorImportOption.REPLACE
names=list(J["stats"]); new_me=[n for n in names if changed("mesh4:"+n if n in("SM_WTC3","SM_Antenna","SM_Signal","SM_Plaza","SM_HotelLobby") else "mesh3:"+n,J["stats"][n]["hash"].encode()) or not EA.does_asset_exist("/Game/Meshes/"+n)]
for n in new_me:
    q=EA.load_asset("/Game/Meshes/"+n) if EA.does_asset_exist("/Game/Meshes/"+n) else None      # an existing asset keeps its old import options
    if q and [str(m.material_slot_name) for m in q.static_materials]!=J["stats"][n].get("mats"): EA.delete_asset("/Game/Meshes/"+n); continue     # a reimport would keep the old order of materials
    if q: q.get_editor_property("asset_import_data").set_editor_property("vertex_color_import_option",unreal.VertexColorImportOption.REPLACE)
new_me+=[n for n in names if n+"_LOD1" in new_me and n not in new_me]; AT.import_asset_tasks([task(f"{R}/export/{n}.fbx","/Game/Meshes",o) for n in new_me]); S={}; bad=[]; warn(f"WTCRESULT textures {len(new_tx)} meshes {len(new_me)} reimported")
SE=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for n in names:
    s=EA.load_asset("/Game/Meshes/"+n); S[n]=s
    SL=[x.copy() for x in s.static_materials]; dirty=False                       # all slots at once: every single change rebuilds the whole mesh
    for sm in SL:
        k=str(sm.material_slot_name)
        if k not in M: bad.append((n,k))
        elif sm.material_interface!=M[k]: sm.set_editor_property("material_interface",M[k]); dirty=True
    if dirty: s.set_editor_property("static_materials",SL)
    lost=[str(x.material_slot_name) for x in s.static_materials if x.material_interface!=M.get(str(x.material_slot_name))]
    if lost: warn(f"WTCRESULT LOST materials {n} {lost}")
    if n not in new_me: continue
    b=s.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); b.set_editor_property("double_sided_geometry",True)
nc=[n for n,h in CJ.items() if changed("city1:"+n,h.encode()) or not EA.does_asset_exist("/Game/Meshes/"+n)]
for n in nc:
    if EA.does_asset_exist("/Game/Meshes/"+n): EA.delete_asset("/Game/Meshes/"+n)
AT.import_asset_tasks([task(f"{R}/export/{n}.fbx","/Game/Meshes",o) for n in nc])
for n in CJ:
    s=EA.load_asset("/Game/Meshes/"+n)
    for i,sm in enumerate(s.static_materials): s.set_material(i,M[str(sm.material_slot_name)])
    if n in nc: b=s.get_editor_property("body_setup"); b.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); s.set_editor_property("generate_mesh_distance_field",False) if False else None
    CJ[n]=s
warn(f"WTCRESULT city meshes {len(CJ)} new {len(nc)}")
lod=[]
for n in names:
    if n+"_LOD1" in S and n in new_me:
        r=SE.set_lod_from_static_mesh(S[n],1,S[n+"_LOD1"],0,True); lod.append((r,SE.get_lod_count(S[n]),[round(v,3) for v in SE.get_lod_screen_sizes(S[n])]))
warn(f"WTCRESULT lods {lod}")
b=S["SM_WTC5"].get_bounding_box(); warn(f"WTCRESULT WTC5 bounds cm {b.min} {b.max}"); warn(f"WTCRESULT unmatched {bad} without colours {[n for n in names if not SE.has_vertex_colors(S[n])]}")
# ---------- level
LE=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); AS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if EA.does_asset_exist("/Game/Maps/WTC"): LE.load_level("/Game/Maps/WTC"); [AS.destroy_actor(a) for a in AS.get_all_level_actors()]
else: LE.new_level("/Game/Maps/WTC")
for i,p in enumerate(J["placements"]):
    if p["mesh"] in ("SM_SnowFlakes","SM_LiftLeaf"): continue       # spawned by the game
    a=AS.spawn_actor_from_object(S[p["mesh"]],unreal.Vector(p["x"]*100,-p["y"]*100,p["z"]*100),unreal.Rotator(roll=0,pitch=0,yaw=-p["yaw"])); a.set_actor_scale3d(unreal.Vector(p["s"],p["s"],p["s"])); a.set_folder_path(p["mesh"].split("_")[1])
    c=a.static_mesh_component; q=J["stats"][p["mesh"]]
    if p["mesh"] in ("SM_RevolvingDoor","SM_SwingDoors"): c.set_collision_profile_name("NoCollision")  # doors do not move, so people pass through them; trees, poles and towers stay solid
    if p.get("nc") or not q["collide"] and q.get("helper"): c.set_collision_profile_name("NoCollision")
    if q.get("helper") and (p["mesh"][:6]=="SM_HP_" or p["mesh"][:6]=="SM_HQ_" and q["maxd"]): c.set_editor_property("affect_distance_field_lighting",False); a.set_folder_path("Rooms")
    if q["maxd"]: c.set_editor_property("ld_max_draw_distance",float(q["maxd"])); c.set_cast_shadow(p["mesh"][:6] in("SM_HP_","SM_HQ_"))      # shadows of the nearest room lamps
    if p.get("g"): a.set_editor_property("tags",["G_"+p["g"]]); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    if any(w in p["mesh"] for w in ("Lights","Strand","Banner","Rugs","SM_LobbyLamps")): c.set_cast_shadow(False); c.set_editor_property("affect_distance_field_lighting",False)
    if p["mesh"].startswith("SM_TowerPane"): c.set_cast_shadow(False); c.set_editor_property("affect_distance_field_lighting",False); c.set_editor_property("affect_dynamic_indirect_lighting",False)
    if p["mesh"]=="SM_Sphere": a.set_editor_property("tags",["Sphere"]); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    if p["mesh"]=="SM_StarDome": c.set_cast_shadow(False); c.set_editor_property("affect_distance_field_lighting",False)
    if q["seed"]: c.set_default_custom_primitive_data_float(0,(i*.6180339)%1)
for n,s in CJ.items():
    a=AS.spawn_actor_from_object(s,unreal.Vector(0,0,0),unreal.Rotator(0,0,0)); a.set_folder_path("City"); c=a.static_mesh_component; near=n.startswith("SM_City_Near") or n=="SM_WFC"
    if not near: c.set_collision_profile_name("NoCollision")
    c.set_cast_shadow(near or n[:9]=="SM_City_A"); c.set_editor_property("affect_distance_field_lighting",near); c.set_editor_property("affect_dynamic_indirect_lighting",near)
def sp(c,z=0,r=(0,0,0)): return AS.spawn_actor_from_class(c,unreal.Vector(0,0,z),unreal.Rotator(roll=r[0],pitch=r[1],yaw=r[2]))
def st(o,**k): [o.set_editor_property(a,b) for a,b in k.items()]
# late morning near the equinox: sun from project south-east, 43 deg up
sun=sp(unreal.DirectionalLight,50000,(0,-43,-138)); c=sun.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); st(c,intensity=95000.0,atmosphere_sun_light=True,light_source_angle=.53,dynamic_shadow_distance_movable_light=52000.0,dynamic_shadow_cascades=4,cascade_distribution_exponent=3.0,use_temperature=True,temperature=5500.0,contact_shadow_length=.03)
sp(unreal.SkyAtmosphere); k=sp(unreal.SkyLight,3000).light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); st(k,real_time_capture=True,intensity=1.0,light_color=unreal.Color(r=255,g=250,b=244,a=255),lower_hemisphere_is_black=False)
f=sp(unreal.ExponentialHeightFog).component; st(f,fog_density=.004,fog_height_falloff=.05,start_distance=15000.0,fog_cutoff_distance=9000000.0)   # starts 150 m away, so rooms stay clear
sp(unreal.VolumetricCloud)
for cx,cy in ((-114.075,169.425),(114.075,-169.425)):       # soft lobby fill, no shadows
    for x in (-86,0,86):
        for y in (-86,0,86):
            if x or y:
                l=AS.spawn_actor_from_class(unreal.PointLight,unreal.Vector((cx+x)*30.48,-(cy+y)*30.48,52*30.48)); c=l.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
                st(c,intensity_units=unreal.LightUnits.LUMENS,intensity=560000.0,attenuation_radius=2600.0,source_radius=60.0,cast_shadows=False,use_temperature=True,temperature=6300.0,specular_scale=.3); l.set_folder_path("LobbyLights"); l.set_editor_property("tags",["Lobby"])
for cx,cy in ((-114.075,169.425),(114.075,-169.425)):       # downlights under the mezzanine
    for x in (-88,-30,30,88):
        for y in (-88,-30,30,88):
            if abs(x)>80 or abs(y)>80:
                l=AS.spawn_actor_from_class(unreal.PointLight,unreal.Vector((cx+x)*30.48,-(cy+y)*30.48,15*30.48)); c=l.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
                st(c,intensity_units=unreal.LightUnits.LUMENS,intensity=70000.0,attenuation_radius=1500.0,source_radius=40.0,cast_shadows=False,use_temperature=True,temperature=5600.0,specular_scale=.2); l.set_folder_path("LobbyLights"); l.set_editor_property("tags",["Lobby"])
# lamps and hotel rooms: kind -> lumens by day, reach cm, kelvin, height is in the exported list. AWTCSky turns them up and down with the hour
KIND=dict(lamp=(42000.,3400.,2700.),street=(30000.,2800.,2050.),spill=(13000.,2100.,3000.),hotel=(75000.,1900.,3900.),green=(60000.,2300.,3000.),office=(65000.,2300.,4500.),dine=(52000.,2100.,3100.),bar=(30000.,1700.,2800.),deck=(105000.,2500.,5000.),fest=(26000.,2000.,2300.),stage=(60000.,2000.,3300.),room=(45000.,1400.,4400.))
for q in J["lights"]:
    lm,rad_,kel=KIND[q["k"]]; lm=q.get("lm",lm); rad_=q.get("r",rad_/100)*100; x,y,z=q["p"]; l=AS.spawn_actor_from_class(unreal.PointLight,unreal.Vector(x*100,-y*100,z*100)); c=l.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    st(c,intensity_units=unreal.LightUnits.LUMENS,intensity=lm,attenuation_radius=rad_,source_radius=35.0,cast_shadows=False,use_temperature=True,temperature=kel,specular_scale=.18 if q["k"] in ("office","dine","bar","deck","room") else .35); l.set_folder_path("NightLights"); (c.set_editor_property("max_draw_distance",7000.0 if q["k"]=="room" else 12000.0),c.set_editor_property("max_distance_fade_range",2000.0)) if q["k"] in ("office","dine","bar","deck","room") else None; l.set_editor_property("tags",[q["k"].capitalize()])
v=sp(unreal.PostProcessVolume); v.set_editor_property("unbound",True); s=v.settings
for a,b in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_HISTOGRAM,auto_exposure_min_brightness=6.0,auto_exposure_max_brightness=15.6,auto_exposure_bias=-.35,local_exposure_highlight_contrast_scale=.72,local_exposure_shadow_contrast_scale=.82,bloom_intensity=.3,vignette_intensity=.22,ambient_occlusion_intensity=.6,ambient_occlusion_radius=120.0,motion_blur_amount=0.0,white_temp=6500.0,lumen_reflection_quality=1.0,lumen_max_reflection_bounces=1,sharpen=.7,color_contrast=unreal.Vector4(1.06,1.06,1.06,1)).items():
    s.set_editor_property("override_"+a,True); s.set_editor_property(a,b)
v.set_editor_property("settings",s)
F=30.48; AS.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(330*F,-60*F,22*F+95),unreal.Rotator(roll=0,pitch=16,yaw=192))
for i in range(10):      # pictures of the city fronts stay in memory: no smeared windows while you turn around
    for e in ("","_N"):
        t=unreal.load_asset(f"/Game/Textures/T_Fac{i}{e}")
        if t and not t.get_editor_property("never_stream"): t.set_editor_property("never_stream",True)
LE.save_current_level(); EA.save_directory("/Game",True,True); json.dump(HN,open(HF,"w"))
warn(f"WTCRESULT done actors={len(AS.get_all_level_actors())} secs={time.time()-t0:.0f}")
unreal.SystemLibrary.quit_editor()
