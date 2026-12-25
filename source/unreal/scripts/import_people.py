"""Imports the Rocketbox people (MIT) as skeletal meshes with movements and materials. Skips what exists unless WTC_FULL=1."""
import unreal,os,re,time
RB=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))).replace(chr(92),'/')+"/reference/rocketbox"; D="/Game/People"; HB=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))).replace(chr(92),'/')+"/helper/people/rocketbox"; DIRS=(RB,HB); t0=time.time(); FULL=bool(os.environ.get("WTC_FULL")); warn=unreal.log_warning
AT=unreal.AssetToolsHelpers.get_asset_tools(); EA=unreal.EditorAssetLibrary; ML=unreal.MaterialEditingLibrary; MP=unreal.MaterialProperty
def task(f,dst,name,opt=None):
    t=unreal.AssetImportTask(); t.filename=f; t.destination_path=dst; t.destination_name=name; t.automated=True; t.replace_existing=True; t.save=False
    if opt: t.options=opt
    return t
# textures
SRC={f:d for d in DIRS for f in os.listdir(d+"/avatars")}; tg=[f for f in SRC if f.endswith(".tga")]; todo=[f for f in tg if FULL or not EA.does_asset_exist(f"{D}/Tex/{f[:-4]}")]
AT.import_asset_tasks([task(f"{SRC[f]}/avatars/{f}",D+"/Tex",f[:-4]) for f in todo])
SUIT=("f014","f015","f016","f020","m005","m008","m016","m020")
for f in todo:
    a=EA.load_asset(f"{D}/Tex/{f[:-4]}"); n=f[:-4]
    if n.endswith(("_normal","_normal_a")): a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP); a.set_editor_property("srgb",False)
    if n.endswith("_specular"): a.set_editor_property("srgb",False); a.set_editor_property("max_texture_size",512)
    elif not n.startswith(SUIT): a.set_editor_property("max_texture_size",1024)
warn(f"WTCRESULT people textures {len(todo)} secs={time.time()-t0:.0f}")
# two parent materials
def ex(m,c,**k):
    e=ML.create_material_expression(m,getattr(unreal,"MaterialExpression"+c),-600,0); [e.set_editor_property(a,b) for a,b in k.items()]; return e
def parent(n,hair):
    p=f"{D}/{n}"
    if EA.does_asset_exist(p): m=EA.load_asset(p); ML.delete_all_material_expressions(m)
    else: m=AT.create_asset(n,D,unreal.Material,unreal.MaterialFactoryNew())
    m.set_editor_property("used_with_skeletal_mesh",True); L=EA.load_asset
    c=ex(m,"TextureSampleParameter2D",parameter_name="Color",texture=L(D+"/Tex/m005_"+("opacity" if hair else "body")+"_color"))
    if hair:
        m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); m.set_editor_property("two_sided",True); m.set_editor_property("opacity_mask_clip_value",.35); ML.connect_material_property(c,"A",MP.MP_OPACITY_MASK); r=ex(m,"Constant",r=.6)
        ML.connect_material_property(c,"RGB",MP.MP_BASE_COLOR); ML.connect_material_property(r,"",MP.MP_ROUGHNESS); ML.connect_material_property(ex(m,"Constant",r=.35),"",MP.MP_SPECULAR)
    else:
        nt=ex(m,"TextureSampleParameter2D",parameter_name="Normal",texture=L(D+"/Tex/m005_body_normal"),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); s=ex(m,"TextureSampleParameter2D",parameter_name="Spec",texture=L(D+"/Tex/m005_body_specular"),sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        ro=ex(m,"ScalarParameter",parameter_name="Rough",default_value=.86); g=ex(m,"ScalarParameter",parameter_name="Gloss",default_value=.55); mu=ex(m,"Multiply"); su=ex(m,"Subtract"); ML.connect_material_expressions(s,"R",mu,"A"); ML.connect_material_expressions(g,"",mu,"B"); ML.connect_material_expressions(ro,"",su,"A"); ML.connect_material_expressions(mu,"",su,"B")
        ML.connect_material_property(c,"RGB",MP.MP_BASE_COLOR); ML.connect_material_property(nt,"RGB",MP.MP_NORMAL); ML.connect_material_property(su,"",MP.MP_ROUGHNESS); ML.connect_material_property(ex(m,"Constant",r=.4),"",MP.MP_SPECULAR)
    ML.recompile_material(m); return m
PB,PH=parent("M_Person",False),parent("M_PersonHair",True)
def none_():                                                 # nothing drawn: weapons of the police figures
    p=f"{D}/M_PersonNone"
    if EA.does_asset_exist(p): return EA.load_asset(p)
    m=AT.create_asset("M_PersonNone",D,unreal.Material,unreal.MaterialFactoryNew()); m.set_editor_property("used_with_skeletal_mesh",True); m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_MASKED); ML.connect_material_property(ex(m,"Constant",r=0.),"",MP.MP_OPACITY_MASK); ML.recompile_material(m); return m
def inst(slot):
    if re.search("gun|pistol|helmet",slot,re.I): return none_()
    p,part=slot.split("_",1); part=part.replace("equpiment","equipment"); hair=part in("opacity","glasses"); n="MI_"+slot; q=f"{D}/Mat/{n}"
    m=EA.load_asset(q) if EA.does_asset_exist(q) else AT.create_asset(n,D+"/Mat",unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m,PH if hair else PB)
    S=lambda k,t:ML.set_material_instance_texture_parameter_value(m,k,EA.load_asset(f"{D}/Tex/{p}_{t}"))
    al="_a" if part=="A_head" else ""; part="head" if al else part; S("Color","glasses_opacity_color" if part=="glasses" else part+"_color"+al)
    if not hair:
        for k_,x_,d_ in (("Normal","normal","m005_body_normal"),("Spec","specular","m005_body_specular")): y_=f"{D}/Tex/{p}_{part}_{x_}{al}"; ML.set_material_instance_texture_parameter_value(m,k_,EA.load_asset(y_ if EA.does_asset_exist(y_) else f"{D}/Tex/{d_}"))
        ML.set_material_instance_scalar_parameter_value(m,"Rough",.62 if part=="head" else .88)
    ML.update_material_instance(m); return m
# meshes: one skeleton for men, one for women
SK=unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); skel={}; res=[]
for f in sorted((x for x in SRC if x.endswith(".fbx")),key=lambda x:(SRC[x]!=RB,x)):
    n=f[:-4]; g="f" if "Female" in n else "m"; q=f"{D}/Mesh/{n}"
    if FULL or not EA.does_asset_exist(q):
        o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_materials=False; o.import_textures=False; o.import_animations=False; o.create_physics_asset=False; o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH
        d=o.skeletal_mesh_import_data; d.set_editor_property("use_t0_as_ref_pose",False); d.set_editor_property("normal_import_method",unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        if g in skel: o.skeleton=skel[g]
        AT.import_asset_tasks([task(f"{SRC[f]}/avatars/{f}",D+"/Mesh",n,o)])
    m=EA.load_asset(q)
    if g not in skel: skel[g]=m.skeleton
    mats=m.materials; 
    for i in range(len(mats)): z=mats[i]; z.set_editor_property("material_interface",inst(str(z.get_editor_property("material_slot_name")))); mats[i]=z
    m.set_editor_property("materials",mats)
    if SK.get_lod_count(m)<3: SK.regenerate_lod(m,3,False,False)
    b=m.get_bounds(); res.append((n,SK.get_lod_count(m),round(b.box_extent.x),round(b.box_extent.y),round(b.box_extent.z),m.skeleton.get_name()))
warn(f"WTCRESULT people meshes {res} secs={time.time()-t0:.0f}")
ar=[]
ASRC={f:d for d in DIRS for f in os.listdir(d+"/anims")}
for f in sorted(ASRC):
    n=f.replace(".max.fbx",""); q=f"{D}/Anim/{n}"
    if FULL or not EA.does_asset_exist(q):
        o=unreal.FbxImportUI(); o.import_mesh=False; o.import_as_skeletal=True; o.import_animations=True; o.import_materials=False; o.import_textures=False; o.automated_import_should_detect_type=False; o.mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION; o.skeleton=skel[n[0]]
        o.anim_sequence_import_data.set_editor_property("import_bone_tracks",True); o.anim_sequence_import_data.set_editor_property("animation_length",unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME); AT.import_asset_tasks([task(f"{ASRC[f]}/anims/{f}",D+"/Anim",n,o)])
    a=EA.load_asset(q)
    if not a: ar.append((n,"MISSING")); continue
    a.set_editor_property("enable_root_motion",True); a.set_editor_property("force_root_lock",True); a.set_editor_property("root_motion_root_lock",unreal.RootMotionRootLock.ANIM_FIRST_FRAME); ar.append((n,round(a.get_play_length(),2)))
warn(f"WTCRESULT people anims {ar}"); EA.save_directory(D,True,True); warn(f"WTCRESULT people done secs={time.time()-t0:.0f}"); unreal.SystemLibrary.quit_editor()
