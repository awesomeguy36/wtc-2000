# Fountain rings, lamp banners, red pylons and map stands measured by WTC Helper (docs/HELPER_SOURCES.md S/H9). Runs inside build_exterior.py. The optional concert stage is left out.
PP=os.path.join(R,"plaza_pack"); PJ=json.load(open(PP+"/placements_plaza.json")); REN=dict(Sign_Plinth="PylonDark",Sign_Frame="BrushedSteel",Stage_Skirt="MatGrey",Stage_Deck="DarkMetal",Stage_Truss="BrushedSteel",Stage_Roof="FabricWhite",Speaker_Black="SpeakerGrille",Chair_Brown="BronzeMetal")
def near_(p): return math.dist((p["x"]/FT,p["y"]/FT),(fx,fy))<95
PL[:]=[p for p in PL if not(p["mesh"] in("SM_Tub","SM_FlowersTub","SM_Bench") and near_(p)) and p["mesh"] not in("SM_Pylon1","SM_Pylon2")]
for n_ in ("1","2"): bpy.data.objects.remove(bpy.data.objects["SM_Pylon"+n_]); STATS.pop("SM_Pylon"+n_)      # the pale slabs, replaced by the red ones
PQ=[p for p in PJ["placements"] if p["group"]!="summer_concert"]
for n_ in sorted({p["mesh"] for p in PJ["placements"] if p["mesh"].startswith("SM_H_")}):
    k_=set(bpy.data.objects); mk=set(bpy.data.materials); bpy.ops.import_scene.fbx(filepath=f"{PP}/fbx/{n_}.fbx",axis_forward="-Y",axis_up="Z"); new_=[o for o in bpy.data.objects if o not in k_]; o=[o for o in new_ if o.type=="MESH"][0]; bpy.context.view_layer.update(); me=o.data; me.transform(o.matrix_world); uv_=me.uv_layers[0].data; b=B()
    for p in me.polygons:
        q=me.materials[p.material_index].name.split(".")[0]; b.poly([tuple(round(c/FT,4) for c in me.vertices[i].co) for i in p.vertices],REN.get(q,q),None,[tuple(round(c,4) for c in uv_[li].uv) for li in p.loop_indices])
    for x in new_: bpy.data.objects.remove(x)
    for m_ in set(bpy.data.materials)-mk: bpy.data.materials.remove(m_)
    b.out(n_,collide=n_!="SM_H_LampBanners")
for p in PQ: PL.append(dict(mesh=p["mesh"],x=p["x"],y=p["y"],z=p["z"],yaw=p["yaw"]%360,s=p["s"]))
place("SM_H_Pylon2",L.T2[0]-24,L.T2[1]-W-18,0,0)            # Liberty Street entrance
print("RESULT plaza pack",len(PQ))
