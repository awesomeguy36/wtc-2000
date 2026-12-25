"""World meshes for the browser: one Draco-compressed GLB plus world.json. Run after build_exterior.py: blender -b wtc_parts.blend -P export_web.py -- <out dir>"""
import bpy,sys,json,os
OUT=sys.argv[sys.argv.index("--")+1]; R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); J=json.load(open((os.environ.get("WTC_DRAFT") or R+"/export")+"/placements.json"))
for o in list(bpy.data.objects):
    if o.name in ('SM_StarDome','SM_SnowFlakes'): bpy.data.objects.remove(o); continue
    if o.type=="MESH":
        o.data.name=o.name
        if "Col" in o.data.color_attributes: o.data.color_attributes.active_color_name="Col"; o.data.color_attributes.render_color_index=o.data.color_attributes.find("Col")
for m in bpy.data.materials:                                 # names only: the browser has its own materials, and the pictures of the rooms travel as small files
    if m.node_tree:
        for n in list(m.node_tree.nodes):
            if n.type in("TEX_IMAGE","NORMAL_MAP"): m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=OUT+"/world.glb",export_format="GLB",export_yup=True,export_animations=False,export_materials="PLACEHOLDER" if False else "EXPORT",export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=16,export_draco_normal_quantization=10,export_draco_texcoord_quantization=14,export_draco_color_quantization=10,export_texcoords=True,export_normals=True)
T={}
for p in J["placements"]: T.setdefault(p["mesh"],[]).append([round(p["x"],4),round(p["y"],4),round(p["z"],4),round(p["yaw"],3),round(p["s"],4)]+([p["g"]] if p.get("g") else ["",1] if p.get("nc") else []))
T.pop("SM_StarDome",None); T.pop("SM_SnowFlakes",None); json.dump(dict(lights=J["lights"],hotel=T["SM_HotelLobby"][0],place=T,stats={k:dict(tris=v["tris"],collide=v["collide"],maxd=v["maxd"],seed=v["seed"],**({"box":v["box"]} if "box" in v else {})) for k,v in J["stats"].items()}),open(OUT+"/world.json","w")); print("RESULT world",os.path.getsize(OUT+"/world.glb")//1024,"KB",sum(v["tris"] for v in J["stats"].values()),"unique tris",sorted((v["tris"],k) for k,v in J["stats"].items())[-14:])
