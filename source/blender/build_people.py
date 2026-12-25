"""People for the game and the browser, from Microsoft Rocketbox (MIT). Writes web GLBs, reduced crowd GLBs and people_info.json (walk speeds, body axes).
Run: blender -b --factory-startup -P build_people.py -- <rocketbox dir> <out dir> <what: avatars|anims> [name filter]"""
import bpy,sys,os,json,re,math
A=sys.argv[sys.argv.index("--")+1:]; RB,OUT,WHAT=A[:3]; FL=A[3] if len(A)>3 else ""; os.makedirs(OUT,exist_ok=True)
TX={"Business_Female_01":"f014","Business_Female_02":"f015","Business_Female_03":"f016","Business_Female_04":"f020","Business_Male_01":"m005","Business_Male_02":"m008","Business_Male_03":"m020","Business_Male_05":"m016"}
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f): bpy.ops.import_scene.fbx(filepath=f); return next(o for o in bpy.data.objects if o.type=="ARMATURE")
FACE=re.compile(r"Nub|Eye|Jaw|Lip|lip|Tongue|Mouth|Masseter|Caninus|Cheek|brow|MNose")
def glb(f,**k): bpy.ops.export_scene.gltf(filepath=f,export_format="GLB",export_yup=True,export_apply=False,**k)
if WHAT=="avatars":
    for n in sorted(x[:-4] for x in os.listdir(RB+"/avatars") if x.endswith(".fbx") and re.search(FL,x)):
        clear(); arm=load(f"{RB}/avatars/{n}.fbx"); me=next(o for o in bpy.data.objects if o.type=="MESH"); 
        for a in list(bpy.data.actions): bpy.data.actions.remove(a)
        for o in list(bpy.data.objects):
            if o.type=="EMPTY": bpy.data.objects.remove(o)
        # fold the face bones into the head, so a figure needs 50 bones instead of 80
        vg=me.vertex_groups; head=vg["Bip01 Head"].index; fidx={g.index for g in vg if FACE.search(g.name)}
        for v in me.data.vertices:
            w=sum(g.weight for g in v.groups if g.group in fidx)
            if w: 
                h=sum(g.weight for g in v.groups if g.group==head); vg[head].add([v.index],w+h,"REPLACE")
        for i in sorted(fidx,reverse=True): vg.remove(vg[i])
        bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode="EDIT")
        for b in list(arm.data.edit_bones):
            if FACE.search(b.name): arm.data.edit_bones.remove(b)
        bpy.ops.object.mode_set(mode="OBJECT")
        print("MATS",n,[m.name for m in me.data.materials])
        import bmesh; bad={i for i,m in enumerate(me.data.materials) if re.search("gun|pistol|helmet",m.name,re.I)}      # no weapons
        if bad:
            bm=bmesh.new(); bm.from_mesh(me.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in bad],context="FACES"); bm.to_mesh(me.data); bm.free()
        for i,m in enumerate(me.data.materials):
            if i in bad: continue
            nt=m.node_tree; nt.nodes.clear(); p,part=m.name.split("_")[0],"_".join(m.name.split("_")[1:]); alpha=part in("opacity","glasses"); size=1024 if part!="glasses" else 256
            bs=nt.nodes.new("ShaderNodeBsdfPrincipled"); o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(bs.outputs[0],o.inputs[0]); bs.inputs["Roughness"].default_value=.55 if "head" in part else .8; bs.inputs["Metallic"].default_value=0
            q_=("head","_a") if part=="A_head" else (part.replace("equpiment","equipment"),""); c=f"{RB}/avatars/{p}_{'glasses_opacity' if part=='glasses' else q_[0]}_color{q_[1]}.tga"; im=bpy.data.images.load(c); im.scale(size,size); t=nt.nodes.new("ShaderNodeTexImage"); t.image=im; nt.links.new(t.outputs[0],bs.inputs["Base Color"])
            if alpha: nt.links.new(t.outputs[1],bs.inputs["Alpha"])
            nf=f"{RB}/avatars/{p}_{q_[0]}_normal{q_[1]}.tga"
            if os.path.exists(nf) and not alpha:
                ni=bpy.data.images.load(nf); ni.colorspace_settings.name="Non-Color"; ni.scale(1024 if part=="body" else 512,1024 if part=="body" else 512); u=nt.nodes.new("ShaderNodeTexImage"); u.image=ni; q=nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(u.outputs[0],q.inputs["Color"]); nt.links.new(q.outputs[0],bs.inputs["Normal"])
        me.name="Body"; kw=dict(export_animations=False,export_image_format="WEBP",export_image_quality=86,export_skins=True,export_influence_nb=4)
        glb(f"{OUT}/{n}.glb",**kw)
        for i in bpy.data.images: 
            if i.size[0]>256: i.scale(max(256,i.size[0]//2),max(256,i.size[1]//2))
        md=me.modifiers.new("d","DECIMATE"); md.ratio=.33; bpy.context.view_layer.objects.active=me; bpy.ops.object.modifier_move_to_index(modifier="d",index=0); bpy.ops.object.modifier_apply(modifier="d"); glb(f"{OUT}/{n}_lo.glb",**kw)
        print("RESULT",n,len(me.data.polygons),os.path.getsize(f"{OUT}/{n}.glb")//1024,os.path.getsize(f"{OUT}/{n}_lo.glb")//1024)
else:
    info={}
    for f in sorted(os.listdir(RB+"/anims")):
        if not re.search(FL,f): continue
        clear(); arm=load(f"{RB}/anims/{f}"); n=f.replace(".max.fbx",""); sc=bpy.context.scene; act=arm.animation_data.action; a,b=map(int,act.frame_range); mh=bpy.data.objects.get("MotionExtractionHelper")
        def at(fr,o): sc.frame_set(fr); return o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
        w0,w1=at(a,arm),at(b,arm); d=dict(frames=b-a,fps=30,root0=[round(v,3) for v in w0.translation],root1=[round(v,3) for v in w1.translation]); 
        if mh: h0,h1=at(a,mh),at(b,mh); d.update(help0=[round(v,3) for v in h0.translation],help1=[round(v,3) for v in h1.translation])
        # which way the body faces: left thigh to right thigh, turned a quarter
        sc.frame_set((a+b)//2); e=arm.evaluated_get(bpy.context.evaluated_depsgraph_get()); pb=e.pose.bones; L_=e.matrix_world@pb["Bip01 L Thigh"].head; R_=e.matrix_world@pb["Bip01 R Thigh"].head; v=R_-L_; d["face_yaw"]=round(math.degrees(math.atan2(v.x,-v.y)),1); d["pelvis"]=[round(q,3) for q in (e.matrix_world@pb["Bip01 Pelvis"].head)]
        foot=min((e.matrix_world@pb[x].head).z for x in("Bip01 L Toe0","Bip01 R Toe0")); d["toe_z"]=round(foot,3); info[n]=d
        for o in list(bpy.data.objects):
            if o is not arm: bpy.data.objects.remove(o)
        bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode="EDIT")
        for q in list(arm.data.edit_bones):
            if FACE.search(q.name): arm.data.edit_bones.remove(q)
        bpy.ops.object.mode_set(mode="OBJECT"); act.name=n; sc.frame_start,sc.frame_end=a,b
        glb(f"{OUT}/{n}.glb",export_animations=True,export_animation_mode="ACTIVE_ACTIONS",export_frame_step=1 if b-a<80 else 4,export_force_sampling=True,export_optimize_animation_size=True,export_materials="NONE",export_nla_strips_merged_animation_name=n)
        print("RESULT",n,d,os.path.getsize(f"{OUT}/{n}.glb")//1024)
    json.dump(info,open(f"{OUT}/anim_info{'_'+FL if FL else ''}.json","w"),indent=1)
