"""Preview of the hotel: blender -b wtc_parts.blend -P hlook.py -- out.png w|r x y z tx ty tz ...   w = project feet, r = room frame feet"""
import bpy,sys,math,json; from mathutils import Vector,Matrix
sys.path.insert(0,"../"); import layout as L
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; F=.3048
W0,W1=L.WTC3[5],L.WTC3[4]; hl=math.dist(W0,W1); hu=((W1[0]-W0[0])/hl,(W1[1]-W0[1])/hl); Y=math.atan2(hu[1],hu[0])
hw=lambda s,t:(W0[0]+hu[0]*(s+L.HOTEL_IN)-hu[1]*t,W0[1]+hu[1]*(s+L.HOTEL_IN)+hu[0]*t)
keep={"SM_WTC3","SM_HotelLobby","SM_HotelGround","SM_WTC3_Sign","SM_Streets","SM_Lobby","SM_HotelLink","SM_HotelLinkSign","SM_SiteWalk","SM_Plaza"}
for o in list(sc.objects): 
    o.hide_render=o.name not in keep
    if o.name in("SM_HotelLobby","SM_HotelGround"): x,y=hw(0,0); o.matrix_world=Matrix.Translation((x*F,y*F,0))@Matrix.Rotation(Y,4,"Z")
    if o.name in("SM_Lobby","SM_HotelLink","SM_HotelLinkSign"): o.matrix_world=Matrix.Translation((L.T1[0]*F,L.T1[1]*F,0))
    if o.name=="SM_WTC3_Sign": o.matrix_world=Matrix.Translation((W0[0]*F,W0[1]*F,0))@Matrix.Rotation(Y,4,"Z")
C=dict(Brass=(.75,.5,.18,1,.25),HotelWood=(.55,.3,.13,0,.4),HotelDoor=(.2,.08,.04,0,.3),RedMarble=(.4,.09,.05,0,.2),DarkGranite=(.03,.03,.03,0,.2),HotelCarpet=(.3,.2,.12,0,.9),FabricRose=(.5,.1,.1,0,.8),FabricTeal=(.08,.2,.2,0,.8),SignRed=(.7,.03,.03,0,.5),Water=(.1,.2,.25,0,.05),PlazaStone=(.35,.27,.2,0,.8),FrameWhite=(.85,.85,.85,0,.4),PianoBlack=(.01,.01,.01,0,.1),DarkGlass=(.02,.02,.03,0,.1))
for m in bpy.data.materials:
    c=C.get(m.name,(.75,.72,.66,0,.5)); m.use_nodes=True; n=m.node_tree.nodes.get("Principled BSDF"); n.inputs["Base Color"].default_value=(*c[:3],1); n.inputs["Metallic"].default_value=c[3]; n.inputs["Roughness"].default_value=c[4]
    if "Glass" in m.name and m.name!="DarkGlass" and m.name!="HotelGlass": n.inputs["Alpha"].default_value=.12
    if "Glow" in m.name or m.name=="LightPanel": n.inputs["Emission Color"].default_value=(1,.75,.4,1); n.inputs["Emission Strength"].default_value=4
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.45,.55,.7,1); w.node_tree.nodes["Background"].inputs[1].default_value=.8
l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); l.data.energy=3; l.rotation_euler=(math.radians(50),0,math.radians(-60)); sc.collection.objects.link(l)
for p in json.load(open("../export/placements.json"))["lights"] if False else []: pass
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=5000; cam.data.lens=20; sc.render.resolution_x,sc.render.resolution_y=960,600
h=bpy.data.objects.new("h",bpy.data.lights.new("h","POINT")); h.data.energy=1500; h.data.shadow_soft_size=1; sc.collection.objects.link(h)
i=1; k=0
while i<len(a):
    q=[float(x) for x in a[i+1:i+7]]; f=(lambda x,y,z:Vector((x,y,z))) if a[i]=="w" else (lambda x,y,z:Vector((*hw(x,y),z)))
    p,t=f(*q[:3])*F,f(*q[3:])*F; h.hide_render=a[i]=="w"; cam.location=p; h.location=p+Vector((0,0,1)); cam.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=a[0].replace(".png",f"_{k}.png"); bpy.ops.render.render(write_still=True); i+=7; k+=1
