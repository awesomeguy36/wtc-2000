# Materials of WTC Helper's rooms: one parent, instances with their own pictures (helper/ready/common-v1/materials.json). Runs inside import_scene.py
HR=R+"/../helper/ready"; HP_=[d for d in ("common-v1","common-v2","common-v2b","stage-v2","wtc4-v2","wtc5-v2","wtc6-v2","../../source/own-v1") if os.path.exists(f"{HR}/{d}/materials.json")]; HD="/Game/Rooms"; HM={}
PIC={}                                                                              # picture file -> kind: c colour, n normal, r data
HV=[(f"{HR}/{d}",n,v) for d in HP_ for n,v in json.load(open(f"{HR}/{d}/materials.json")).items()]
for HC,n,v in HV:
    HM[n]=v
    for k,t in (("color","c"),("normal_gl","n"),("roughness","r"),("metallic_map","r")):
        if isinstance(v.get(k),str): PIC[f"{HC}/{v[k]}"]=t
FLAT={"T_HW_White":"c","T_HW_Data":"r","T_HW_Flat":"n"}; files={**PIC,**{f"{R}/textures/HW/{n}.png":t for n,t in FLAT.items()}}
todo=[f for f in files if changed("room:"+os.path.basename(f),fbytes(f)) or not EA.does_asset_exist(f"{HD}/Tex/{os.path.basename(f)[:-4]}")]; AT.import_asset_tasks([task(f,HD+"/Tex") for f in todo])
HT=lambda f:EA.load_asset(f"{HD}/Tex/{os.path.basename(f)[:-4]}")
for f in todo:
    a=HT(f); t=files[f]
    if t=="n": a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb",False); a.set_editor_property("flip_green_channel",True)
    if t=="r": a.set_editor_property("srgb",False); a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_MASKS)
HSRC=open(R+"/unreal/scripts/materials_rooms.py",encoding="utf-8").read()
def room_parent(n,glass=False):
    m=EA.load_asset(f"{HD}/{n}") if EA.does_asset_exist(f"{HD}/{n}") else AT.create_asset(n,HD,unreal.Material,unreal.MaterialFactoryNew()); ML.delete_all_material_expressions(m); ST=unreal.MaterialSamplerType
    if glass:
        m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property("two_sided",True); m.set_editor_property("translucency_lighting_mode",unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        prop(col(m,(.02,.025,.025)),"",MP.MP_BASE_COLOR); scalar(m,.05,MP.MP_ROUGHNESS); scalar(m,.13,MP.MP_OPACITY); ML.recompile_material(m); return m
    S=lambda k,d:ex(m,"ScalarParameter",parameter_name=k,default_value=d)
    u=ex(m,"Multiply"); con(ex(m,"TextureCoordinate"),"",u,"A"); con(S("Tile",1.),"",u,"B")
    def tp(k,t,st): e=ex(m,"TextureSampleParameter2D",parameter_name=k,texture=HT(t),sampler_type=st); con(u,"",e,"UVs"); return e
    c=tp("Color","T_HW_White.png",ST.SAMPLERTYPE_COLOR); n=tp("Normal","T_HW_Flat.png",ST.SAMPLERTYPE_NORMAL); r=tp("Rough","T_HW_Data.png",ST.SAMPLERTYPE_MASKS); q=tp("MetalMap","T_HW_Data.png",ST.SAMPLERTYPE_MASKS)
    ti=ex(m,"VectorParameter",parameter_name="Tint",default_value=unreal.LinearColor(1,1,1,1)); gl=ex(m,"VectorParameter",parameter_name="Glow",default_value=unreal.LinearColor(0,0,0,1))
    def mul(a,ao,b,bi): e=ex(m,"Multiply"); con(a,ao,e,"A"); con(b,bi,e,"B"); return e
    b=mul(c,"RGB",ti,""); prop(b,"",MP.MP_BASE_COLOR); prop(n,"RGB",MP.MP_NORMAL); prop(mul(r,"R",S("RoughK",1.),""),"",MP.MP_ROUGHNESS); prop(mul(q,"R",S("MetalK",0.),""),"",MP.MP_METALLIC)
    e=mul(b,"",gl,""); k=custom(m,"return lerp(1.,.075,N);",dict(N=hour(m)),kind=CO.CMOT_FLOAT1); prop(mul(e,"",k,""),"",MP.MP_EMISSIVE_COLOR); ML.recompile_material(m); return m      # bright by day because the eye is set for daylight, as our other lamps
ALLH=all(EA.does_asset_exist(f"{HD}/Mat/MI_{n}") for n in HM)
if changed("materials_rooms",(HSRC+json.dumps(HM,sort_keys=True)).encode()) or not ALLH:
    if "hour" not in globals(): exec(compile(MATSRC.split("# ---------- metal skins")[0].replace("F1,F3=CO.CMOT_FLOAT1,CO.CMOT_FLOAT3; M={}","F1,F3=CO.CMOT_FLOAT1,CO.CMOT_FLOAT3"),"materials_help.py","exec"),globals())
    PA,PG=room_parent("M_Room"),room_parent("M_RoomGlass",True)
    for n,v in HM.items():
        q=f"{HD}/Mat/MI_{n}"; m=EA.load_asset(q) if EA.does_asset_exist(q) else AT.create_asset("MI_"+n,HD+"/Mat",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); ML.clear_all_material_instance_parameters(m); ML.set_material_instance_parent(m,PG if v.get("glass") else PA)
        if v.get("glass"): ML.update_material_instance(m); continue
        S=lambda k,x:ML.set_material_instance_scalar_parameter_value(m,k,float(x)); X=lambda k,f:ML.set_material_instance_texture_parameter_value(m,k,HT(f)); V=lambda k,c:ML.set_material_instance_vector_parameter_value(m,k,unreal.LinearColor(*[float(z) for z in c],1.))
        if "color" in v: X("Color",v["color"])
        if "normal_gl" in v: X("Normal",v["normal_gl"])
        if isinstance(v.get("roughness"),str): X("Rough",v["roughness"]); S("RoughK",v.get("roughness_factor",1))
        else: S("RoughK",v.get("roughness",v.get("roughness_factor",.5)))
        if "metallic_map" in v: X("MetalMap",v["metallic_map"]); S("MetalK",1)
        else: S("MetalK",v.get("metallic",0))
        if v.get("uv")=="metres": S("Tile",1/v["tile_m"])
        V("Tint",v.get("tint_linear",v.get("color_linear",(1,1,1))))
        if v.get("emissive"): V("Glow",[1300*v["emissive"]]*3)
        if v.get("emissive_linear"): V("Tint",v["emissive_linear"]); V("Glow",[380*v["strength"]]*3)
        if v.get("two_sided"): o_=m.get_editor_property("base_property_overrides"); o_.set_editor_property("override_two_sided",True); o_.set_editor_property("two_sided",True); m.set_editor_property("base_property_overrides",o_)
        ML.update_material_instance(m)
for n in HM: M[n]=EA.load_asset(f"{HD}/Mat/MI_{n}")
warn(f"WTCRESULT rooms: {len(HM)} materials, {len(todo)} pictures")
