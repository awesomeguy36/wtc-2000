import bpy, json, os, math, sys
from mathutils import Vector
R=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace(chr(92),'/'); bpy.ops.wm.open_mainfile(filepath=R+"/source/blender/wtc_parts.blend")
sc=bpy.context.scene; J=json.load(open(R+"/source/export/placements.json")); parts={o.name:o for o in list(sc.objects)}
for p in J["placements"]:
    o=bpy.data.objects.new("i",parts[p["mesh"]].data); o.location=(p["x"],p["y"],p["z"]); o.rotation_euler[2]=math.radians(p["yaw"]); o.scale=[p["s"]]*3; sc.collection.objects.link(o)
for o in parts.values(): o.hide_render=True
C=dict(Aluminium=(.75,.75,.73),TowerGlass=(.05,.07,.09),Louvre=(.12,.12,.12),PlazaPaving=(.75,.72,.65),Asphalt=(.12,.12,.12),RedGranite=(.42,.2,.16),BronzeMetal=(.07,.06,.05),DarkGlass=(.03,.04,.05),Leaves=(.1,.25,.05),Water=(.1,.25,.3),PlazaStone=(.6,.58,.54),Marble=(.9,.9,.88),LobbyGlass=(.15,.2,.22))
for m in bpy.data.materials: m.diffuse_color=(*C.get(m.name,(.45,.42,.38)),1)
sc.render.engine="BLENDER_WORKBENCH"; s=sc.display.shading; s.light="STUDIO"; s.color_type="MATERIAL"; s.show_shadows=True; s.show_cavity=True; sc.render.resolution_x=1100; sc.render.resolution_y=750
F=.3048; cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=5000
V=(("aerial",(1500,-1500,1500),(150,0,200),32),("plan",(200,60,2600),(200,61,0),42),("plaza",(530,100,27.4),(0,60,150),16),("base",(110,60,27.4),(-10,170,45),20),
 ("lobby_floor",(-200,95,5.4),(-60,240,30),15),("lobby_void",(-30,262,27.4),(-190,225,22),15),("lobby_escalator",(-36,135,5.4),(-36,200,16),15),("lobby_street",(-330,169,8),(-110,169,25),24))
only=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else None
for n,p,t,l in [v for v in V if not only or v[0] in only]:
    cam.location=Vector(p)*F; cam.rotation_euler=((Vector(t)-Vector(p))).to_track_quat("-Z","Y").to_euler(); cam.data.lens=l
    if n=="plan": cam.rotation_euler=(0,0,0)
    sc.render.filepath=f"{R}/docs/shots/preview_{n}.png"; bpy.ops.render.render(write_still=True)
print("RESULT ok")
