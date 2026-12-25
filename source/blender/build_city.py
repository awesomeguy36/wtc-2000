"""Meshes of the city around the WTC from export/city/*.npz (tools/city/make.py). Run: blender -b --factory-startup -P build_city.py -- <web public dir>
Out: export/SM_City_<tile>.fbx, SM_CityGround_*.fbx, SM_CityBridges.fbx, SM_WFCRoofs.fbx, web city.glb. All low detail; heights and outlines are city data, colours are estimates."""
import bpy,sys,os,math,json,time,random,numpy as np
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
R=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")); sys.path.insert(0,R); import layout as L
FT=L.FT; D=os.path.join(R,"export","city"); T0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); ZREF=11.55
mat=lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
def mesh(name,V,F,Cc=None,mt="CityWall",uv=None,flat=True):     # V n x 3 feet, F m x 3
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32)*FT; F=np.asarray(F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set("use_smooth",np.full(len(F),not flat)); me.update(calc_edges=True)
    if Cc is not None: a=me.color_attributes.new("Col","BYTE_COLOR","CORNER"); a.data.foreach_set("color",np.asarray(Cc,np.float32)[F.ravel()].ravel())
    if uv is not None: u=me.uv_layers.new(name="UV"); u.data.foreach_set("uv",np.asarray(uv,np.float32)[F.ravel()].ravel())
    me.materials.append(mat(mt)); me.validate(); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
z=np.load(D+"/buildings.npz"); rows,pts=z["rows"],z["pts"]; rows=rows[~((rows[:,4]<1800)&(rows[:,1]>300)&(rows[:,0]>1000))]; rnd=random.Random(11)
# wall colours (linear): brick, tan brick, limestone, grey concrete, white brick, dark glass; the alpha says how glassy the wall is
PRE=[((.17,.075,.05),.15),((.23,.13,.085),.15),((.30,.24,.17),.2),((.36,.32,.26),.2),((.25,.24,.22),.25),((.42,.40,.36),.25),((.11,.055,.04),.15)]; POST=[((.055,.06,.065),.95),((.10,.12,.13),.9),((.28,.27,.25),.5),((.06,.05,.045),.8),((.36,.35,.33),.45),((.20,.12,.09),.4)]
tiles={}
def tile(b,c):
    if b[0]<2600: return "Near"
    a=int((math.degrees(math.atan2(c[1],c[0]))%360)//60); return ("A" if b[0]<12000 else "B" if b[0]<30000 else "C")+str(a)
exec(compile(open(os.path.join(R,"blender","city_buildings.py"),encoding="utf-8").read(),"city_buildings.py","exec"))      # everything within 12,000 ft
for b in rows:
    if b[0]<12000: continue
    d,h,g,A,y,o,n=b[0],b[1],b[2],b[3],b[4],int(b[5]),int(b[6]); p=pts[o:o+n]; c=p.mean(0); t=tiles.setdefault(tile(b,c),[[],[],[]]); V,F,K=t; i=len(V)
    col,gl=rnd.choice(POST if h>170 and y>=1955 else PRE); j=rnd.uniform(.8,1.2); col=[min(1,q*j) for q in col]+[gl]; z0=min(g,0)-(8 if d<2600 else 25); z1=max(g,-ZREF+2)+h
    old=h>220 and A>8000 and (y<1961) and n<=60             # old skyscrapers step back as they rise; steps are an estimate, outline and top height are data
    lv=[(1.,z0,z1-h*.68),(.76,z1-h*.68,z1-h*.40),(.55,z1-h*.40,z1-h*.10),(.30,z1-h*.10,z1)] if old else [(1.,z0,z1)]
    if h>150 and not old and d<30000 and A>2500: lv.append((.45,z1-1,z1+rnd.uniform(10,22)))
    cap=[tuple(q if (p[q[1]][0]-p[q[0]][0])*(p[q[2]][1]-p[q[0]][1])-(p[q[1]][1]-p[q[0]][1])*(p[q[2]][0]-p[q[0]][0])>0 else q[::-1]) for q in tessellate_polygon([[Vector((x,yy,0)) for x,yy in p]])] if n!=4 else [(0,1,2),(0,2,3)]
    for sc,a0,a1 in lv:
        i=len(V); q=c+(p-c)*sc; V.extend((x,yy,a0) for x,yy in q); V.extend((x,yy,a1) for x,yy in q); K.extend([col]*(2*n))
        for k in range(n): m=(k+1)%n; F.append((i+k,i+m,i+n+m)); F.append((i+k,i+n+m,i+n+k))
        F.extend((i+n+t_[0],i+n+t_[1],i+n+t_[2]) for t_ in cap)
nt=0; names=[]
for k,t_ in sorted(TL.items()): print("RESULT tile",k,t_.out("SM_City_"+k),t_.M); names.append("SM_City_"+k)
for k,(V,F,K) in sorted(tiles.items()): mesh("SM_City_"+k,V,F,K); nt+=len(F); names.append("SM_City_"+k)
# ---- terrain: near and far squares; the far one has a hole where the near one lies. Flat under the project's own streets
t=np.load(D+"/terrain.npz")
def terrain(name,half,Z,mt,hole=0):
    n=Z.shape[0]; g=np.linspace(-half,half,n); X,Y=np.meshgrid(g,g); Z=Z.copy()
    if not hole: dx=np.maximum(np.maximum(-1330-X,X-1630),0); dy=np.maximum(np.maximum(-1930-Y,Y-2050),0); w=np.clip(np.hypot(dx,dy)/260,0,1); Z=np.where(Z>-ZREF,Z*w+(-9)*(1-w),np.where(w<.5,-9.,Z))
    V=np.stack([X,Y,Z],-1).reshape(-1,3); I=np.arange((n-1)*n).reshape(n-1,n)[:,:-1]; q=I.ravel(); F=np.concatenate([np.stack([q,q+1,q+n+1],-1),np.stack([q,q+n+1,q+n],-1)])
    if hole: c=np.abs(V[F]).max((1,2) if False else 1)[:,:2].max(1); F=F[c>hole]
    mesh(name,V,F,None,mt,np.stack([(X+half)/(2*half),(Y+half)/(2*half)],-1).reshape(-1,2),False); return len(F)
nt+=terrain("SM_CityGround_Near",16384.,t["near"],"CityGroundNear"); far=t["far"].copy(); nt+=terrain("SM_CityGround_Far",131072.,far,"CityGroundFar",16000.)
exec(compile(open(os.path.join(R,"blender","city_extras.py"),encoding="utf-8").read(),"city_extras.py","exec"))
names=[o.name for o in bpy.context.collection.objects]; print("RESULT city tris",sum(len(o.data.polygons) for o in bpy.context.collection.objects),"objects",len(names),round(time.time()-T0),"s")
for ob in bpy.context.collection.objects:
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(colors_type="LINEAR",filepath=os.path.join(R,"export",ob.name+".fbx"),use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_NONE",axis_forward="-Y",axis_up="Z",mesh_smooth_type="FACE",add_leaf_bones=False,bake_anim=False)
import hashlib
def hsh(o): m=o.data; a=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",a); b=np.empty(len(m.loops),np.int32); m.loops.foreach_get("vertex_index",b); c=m.color_attributes[0].data if m.color_attributes else []; k=np.empty(len(c)*4,np.float32); len(c) and c.foreach_get("color",k); u=np.empty(len(m.loops)*2,np.float32); m.uv_layers and m.uv_layers[0].data.foreach_get("uv",u); mi=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get("material_index",mi); return hashlib.md5(a.tobytes()+b.tobytes()+k.tobytes()+(u.tobytes()+mi.tobytes()+repr([q.name for q in m.materials]).encode() if len(m.materials)>1 else b"")).hexdigest()
json.dump({o.name:hsh(o) for o in bpy.context.collection.objects},open(D+"/meshes.json","w")); W=sys.argv[sys.argv.index("--")+1]
bpy.ops.export_scene.gltf(filepath=W+"/city.glb",export_format="GLB",export_draco_mesh_compression_enable=True,export_draco_position_quantization=16,export_draco_color_quantization=8,export_draco_texcoord_quantization=14,export_normals=False,export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_materials="EXPORT",export_yup=True)
print("RESULT glb",os.path.getsize(W+"/city.glb")//1024,"KB",round(time.time()-T0),"s")
