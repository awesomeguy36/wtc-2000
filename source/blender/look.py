"""Quick look at one or more meshes with simple Eevee materials: blender -b wtc_parts.blend -P look.py -- out.png mesh lens x y z tx ty tz (feet, mesh frame) [mesh2 ...]"""
import bpy,sys,math; from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; F=.3048; names=a[1].split(",")
for o in sc.objects: o.hide_render=o.name not in names
C=dict(SphereBronze=(.62,.42,.2,1,.3),SpherePatina=(.07,.06,.05,.8,.4),Brass=(.7,.5,.2,1,.2))
for m in bpy.data.materials:
    c=C.get(m.name,(.6,.58,.54,0,.5)); m.use_nodes=True; n=m.node_tree.nodes.get("Principled BSDF"); n.inputs["Base Color"].default_value=(*c[:3],1); n.inputs["Metallic"].default_value=c[3]; n.inputs["Roughness"].default_value=c[4]
    if "Glass" in m.name: n.inputs["Alpha"].default_value=.15
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.45,.6,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); l.data.energy=4; l.rotation_euler=(math.radians(45),0,math.radians(-35)); sc.collection.objects.link(l)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=5000; sc.render.resolution_x,sc.render.resolution_y=700,700
v=[float(x) for x in a[2:]]; cam.data.lens=v[0]
for i in range(0,(len(v)-1)//6):
    q=v[1+i*6:7+i*6]; p,t=Vector(q[:3])*F,Vector(q[3:])*F; cam.location=p; cam.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=a[0].replace(".png",f"_{i}.png"); bpy.ops.render.render(write_still=True)
