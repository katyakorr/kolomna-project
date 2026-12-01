"""Маринкина башня — исправленная мягкая low-poly модель, версия 2.
Blender 5.2. Геометрия и PBR-материалы без внешних текстур.
Запуск: Blender --background --factory-startup --python create_model.py
"""
import bpy, math, json, random
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
random.seed(19)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for data in list(bpy.data.materials):bpy.data.materials.remove(data)
model=bpy.data.collections.new('MODEL · Marinkina tower');bpy.context.scene.collection.children.link(model)
studio=bpy.data.collections.new('STUDIO · not exported');bpy.context.scene.collection.children.link(studio)

def color(value):
    rgb=[int(value[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb)+(1,)

def mat(name,hex,roughness=.72):
    m=bpy.data.materials.new(name);m.diffuse_color=color(hex);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(hex)
    p.inputs['Roughness'].default_value=roughness;p.inputs['Metallic'].default_value=0
    return m

clay=mat('01 · warm terracotta','CE896E')
light_clay=mat('02 · terracotta highlights','E5A184')
stone=mat('03 · warm limestone','F0E2C5')
roof=mat('04 · dusty blue roof','7394A0',.62)
shadow=mat('05 · recessed openings','435960',.9)
wood=mat('06 · soft timber','99745A')
base=mat('07 · sandstone base','D3BFA0')
grass=mat('08 · sage ground','BDCCA9')
leaves=mat('09 · soft green foliage','8EB59D')
leaf_light=mat('10 · light foliage','B3C8A1')


def move_collection(obj,collection=model):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def material(obj,m):obj.data.materials.append(m);return obj

def bevel(obj,amount=.04,segments=2):
    mod=obj.modifiers.new('Soft edges','BEVEL');mod.width=amount;mod.segments=segments
    mod.limit_method='ANGLE';mod.angle_limit=.30
    mod.profile=.5
    return obj

def weighted(obj):
    for f in obj.data.polygons:f.use_smooth=True
    mod=obj.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=50
    return obj

def cube(name,loc,size,m,rounding=.04,segments=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    material(o,m);move_collection(o)
    if rounding:bevel(o,rounding,segments);weighted(o)
    return o

def frustum(name,loc,r1,r2,depth,m,n=20,rounding=0):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r1,radius2=r2,depth=depth,location=loc)
    o=bpy.context.object;o.name=name;move_collection(o);material(o,m)
    if rounding:bevel(o,rounding,2);weighted(o)
    return o

def shape_extrusion(name,profile,radial_inner,radial_outer,angle,center,m=None):
    normal=Vector((math.cos(angle),math.sin(angle),0));tangent=Vector((-math.sin(angle),math.cos(angle),0))
    points=[]
    for distance in [radial_inner,radial_outer]:
        for x,z in profile:points.append(tuple(Vector(center)+normal*distance+tangent*x+Vector((0,0,z))))
    size=len(profile);faces=[tuple(reversed(range(size))),tuple(range(size,size*2))]
    faces += [(i,(i+1)%size,(i+1)%size+size,i+size) for i in range(size)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(points,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);model.objects.link(o)
    if m:material(o,m)
    return o

def arch(w,h):
    r=w/2;bottom=-h/2;cap=h/2-r
    points=[(-r,bottom),(r,bottom),(r,cap)]
    for i in range(1,8):
        angle=math.pi*i/7;points.append((r*math.cos(angle),cap+r*math.sin(angle)))
    return points

def difference(obj,cutters):
    bpy.ops.object.select_all(action='DESELECT')
    for c in cutters:c.select_set(True)
    bpy.context.view_layer.objects.active=cutters[0];bpy.ops.object.join();cutter=bpy.context.object
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Real recessed embrasures','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

# One thin rounded plate: cream sides and a flat sage top, no stacked borders.
def simple_plate():
    rings=[];verts=[];steps=5
    for z,inset in [(0,.045),(.035,0),(.20,0),(.235,.035)]:
        ring=[]
        for sx,sy,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
            for j in range(steps):
                angle=math.radians(start+j*90/(steps-1))
                ring.append(len(verts));verts.append((sx*(3.25-.30)+(.30-inset)*math.cos(angle),sy*(2.30-.30)+(.30-inset)*math.sin(angle),z))
        rings.append(ring)
    count=len(rings[0]);faces=[tuple(reversed(rings[0]))]
    for low,high in zip(rings,rings[1:]):
        faces.extend((low[i],low[(i+1)%count],high[(i+1)%count],high[i]) for i in range(count))
    faces.append(tuple(rings[-1]))
    mesh=bpy.data.meshes.new('Single rounded plate mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('Single thin sage-and-cream plate',mesh);model.objects.link(obj)
    obj.data.materials.append(stone);obj.data.materials.append(grass)
    obj.data.polygons[-1].material_index=1
    weighted(obj)
    return obj
plate=simple_plate()

cx,cy=-1.18,.35
bottom=.435
# Pale battered stone foundation, with a clear collar.
frustum('Battered limestone footing',(cx,cy,bottom+.20),1.31,1.20,.40,stone,20,.04)
frustum('Limestone collar',(cx,cy,.91),1.22,1.22,.15,stone,20,.025)

z0=.97;z1=4.85
body=frustum('Twenty-sided tower body',(cx,cy,(z0+z1)/2),1.19,1.105,z1-z0,clay,20)
# Five staggered levels of blind arched embrasures. The dark back is actual geometry.
cutters=[]
for row,z in enumerate([1.39,2.13,2.88,3.61,4.29]):
    for k in range(5):
        face=(k*4+(2 if row%2 else 0))%20
        angle=(face+.5)*2*math.pi/20
        radius=(1.19+(1.105-1.19)*(z-z0)/(z1-z0))*math.cos(math.pi/20)
        width=.155 if row in [0,4] else .19
        height=.27 if row in [0,4] else .35
        profile=arch(width,height)
        cutter=shape_extrusion('Window cutter',profile,radius-.22,radius+.30,angle,(cx,cy,z))
        cutters.append(cutter)
        dark=shape_extrusion('Recessed embrasure',arch(width*.96,height*.98),radius-.213,radius-.203,angle,(cx,cy,z),shadow)
# Accurate boolean recesses, then restrained bevels and weighted shading.
difference(body,cutters);bevel(body,.022,1);weighted(body)

# A few broad brick accents, rather than texture maps or thousands of bricks.
for i,(face,z) in enumerate([(16,1.73),(17,2.48),(18,3.21),(15,3.95),(2,2.52),(1,3.30),(10,1.80)]):
    angle=(face+.5)*2*math.pi/20
    rad=(1.19+(1.105-1.19)*(z-z0)/(z1-z0))*math.cos(math.pi/20)+.006
    o=cube('Quiet masonry accent',(cx+rad*math.cos(angle),cy+rad*math.sin(angle),z),(.19,.014,.065),light_clay,.009,1)
    o.rotation_euler.z=angle-math.pi/2

# Continuous masonry supports the gallery; corbels are a relief on a solid core.
# Overlapping volumes close the former all-around skylight under the upper tier.
frustum('Continuous masonry behind corbels',(cx,cy,4.95),1.112,1.16,.42,clay,20,.012)
frustum('Lower cornice',(cx,cy,4.79),1.145,1.17,.10,light_clay,20,.015)
for k in range(20):
    angle=(k+.5)*2*math.pi/20
    o=cube('Limestone corbel',(cx+1.16*math.cos(angle),cy+1.16*math.sin(angle),4.965),(.105,.18,.23),stone,.017,1)
    o.rotation_euler.z=angle-math.pi/2
frustum('Overhanging gallery collar',(cx,cy,5.075),1.27,1.27,.14,stone,20,.018)
frustum('Upper brick gallery',(cx,cy,5.43),1.23,1.23,.62,clay,20,.020)
# Deep narrow upper slots and a low-poly timber support rhythm.
for k in range(20):
    angle=(k+.5)*2*math.pi/20
    shape_extrusion('Gallery shadow slot',arch(.085,.38),1.215,1.224,angle,(cx,cy,5.43),shadow)
    angle2=k*2*math.pi/20
    frustum('Roof timber post',(cx+1.235*math.cos(angle2),cy+1.235*math.sin(angle2),5.52),.035,.035,.62,wood,6)
frustum('Timber roof ring',(cx,cy,5.78),1.31,1.31,.095,wood,20,.018)

# Photo-based stepped roof: a shallow outer skirt, a visible short drum,
# then a narrower, steep tent with a gently flared foot (not a merged cone).
frustum('Lower shallow gallery roof',(cx,cy,5.915),1.43,.68,.245,roof,20,.012)
frustum('Raised timber roof drum',(cx,cy,6.125),.675,.675,.25,wood,20,.012)
for k in range(10):
    angle=(k+.5)*2*math.pi/10
    o=cube('Roof drum timber rib',(cx+.676*math.cos(angle),cy+.676*math.sin(angle),6.12),(.035,.030,.18),light_clay,.005,1)
    o.rotation_euler.z=angle-math.pi/2
# Revolved closed profile avoids a seam between the flared foot and steep tent.
def tent_roof():
    n=20;profile=[(.79,6.225),(.79,6.255),(.625,6.34),(.055,7.34),(.018,7.37)]
    verts=[(cx+r*math.cos(i*2*math.pi/n),cy+r*math.sin(i*2*math.pi/n),z) for r,z in profile for i in range(n)]
    faces=[tuple(reversed(range(n)))]
    for row in range(len(profile)-1):
        faces.extend((row*n+i,row*n+(i+1)%n,(row+1)*n+(i+1)%n,(row+1)*n+i) for i in range(n))
    faces.append(tuple(range((len(profile)-1)*n,len(profile)*n)))
    mesh=bpy.data.meshes.new('Stepped tent roof mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('Narrow steep tent with flared foot',mesh);model.objects.link(obj);material(obj,roof);weighted(obj)
tent_roof()
frustum('Roof tip',(cx,cy,7.395),.023,.018,.10,wood,8,.006)
bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=5,radius=.045,location=(cx,cy,7.465))
finial=bpy.context.object;finial.name='Small roof finial';move_collection(finial);material(finial,stone)
for p in finial.data.polygons:p.use_smooth=True

# Small surviving wall fragment attached to the tower.
wall_x=1.43;wall_y=.74
cube('Kremlin wall body',(wall_x,wall_y,1.67),(3.28,.57,2.47),clay,.065,2)
cube('Wall limestone foundation',(wall_x,wall_y,.57),(3.36,.68,.29),stone,.055,2)
cube('Wall brick cap',(wall_x,wall_y,2.91),(3.34,.65,.15),light_clay,.035,2)
# Narrow blind openings on the face of the wall.
for i,x in enumerate([.17,.72,1.27,1.82,2.37,2.92]):
    cube('Wall arrow slit',(x,wall_y-.294,2.49),(.075,.016,.46),shadow,.020,2)
    cube('Outer wall timber roof post',(x,wall_y-.29,3.04),(.055,.065,.34),wood,.008,1)
    cube('Inner wall masonry roof pier',(x,wall_y+.24,3.045),(.125,.14,.29),clay,.015,1)
# Continuous eave beams actually meet the roof above the paired supports.
for offset in [-.29,.24]:
    cube('Wall roof supporting beam',(wall_x,wall_y+offset,3.16),(3.35,.085,.075),wood,.012,1)
# Roof is a closed pitched prism, without textures.
verts=[(-.30,wall_y-.50,3.13),(3.17,wall_y-.50,3.13),(3.17,wall_y,3.36),(-.30,wall_y,3.36),(-.30,wall_y+.50,3.13),(3.17,wall_y+.50,3.13)]
faces=[(0,1,2,3),(3,2,5,4),(0,4,5,1),(0,3,4),(1,5,2)]
mesh=bpy.data.meshes.new('Wall roof mesh');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new('Soft pitched wall roof',mesh);model.objects.link(o);material(o,roof);bevel(o,.045,2);weighted(o)
cube('Wall lower slit',(2.20,wall_y-.298,1.29),(.12,.019,.20),shadow,.02,2)

# Small paving slabs lead from the foreground to the tower.
for i in range(4):
    cube('Paving stone',(cx+.05,-1.66+i*.29,.455),(.72,.24,.065),stone,.055,2)

def foliage(name,loc,scale,m,subdivisions=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions,radius=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;move_collection(o);material(o,m)
    for p in o.data.polygons:p.use_smooth=True
    return o

def tree(x,y,size=1):
    frustum('Little tree trunk',(x,y,.73),.075,.052,.62,wood,8)
    foliage('Rounded tree crown',(x,y,1.27),(.38*size,.34*size,.51*size),leaves)
    foliage('Crown light lobe',(x+.17*size,y-.02,1.42),(.24*size,.24*size,.33*size),leaf_light)

tree(2.52,-1.18,.95)
foliage('Sage bush',(1.60,-1.40,.70),(.39,.32,.33),leaf_light)
foliage('Bush small lobe',(1.91,-1.37,.65),(.25,.25,.25),leaves)
foliage('Small rear bush',(-2.72,1.04,.71),(.31,.31,.35),leaves)

# All architecture and plants settle onto the new plate's lower top surface.
for obj in model.objects:
    if obj != plate:obj.location.z-=.20

# Record the actual evaluated cost of each source part for future optimisation.
depsgraph=bpy.context.evaluated_depsgraph_get();costs=[]
for obj in model.objects:
    if obj.type!='MESH':continue
    evaluated=obj.evaluated_get(depsgraph);mesh=evaluated.to_mesh();mesh.calc_loop_triangles()
    costs.append({'part':obj.name,'triangles':len(mesh.loop_triangles)})
    evaluated.to_mesh_clear()
(OUT/'geometry-budget.json').write_text(json.dumps(sorted(costs,key=lambda part:-part['triangles']),ensure_ascii=False,indent=2)+'\n')

# Apply modifiers only to the export copies; preserve the editable original collection.
export_collection=bpy.data.collections.new('EXPORT · joined by material');bpy.context.scene.collection.children.link(export_collection)
export_objects=[]
for source in list(model.objects):
    if source.type!='MESH':continue
    copy=source.copy();copy.data=source.data.copy();export_collection.objects.link(copy)
    bpy.context.view_layer.objects.active=copy;copy.select_set(True)
    for modifier in list(copy.modifiers):
        try:bpy.ops.object.modifier_apply(modifier=modifier.name)
        except RuntimeError:copy.modifiers.remove(modifier)
    export_objects.append(copy);copy.select_set(False)
bpy.ops.object.select_all(action='DESELECT')
for o in export_objects:o.select_set(True)
bpy.context.view_layer.objects.active=export_objects[0];bpy.ops.object.join()
export_obj=bpy.context.object;export_obj.name='Marinkina tower · soft low-poly'
# One mesh, a small material palette and indexed triangles. No UVs, animations or textures.
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
export_obj.data.calc_loop_triangles()
triangles=len(export_obj.data.loop_triangles)
vertices=len(export_obj.data.vertices)
GLB=OUT/'marinkina-tower.glb'
bpy.ops.export_scene.gltf(filepath=str(GLB),export_format='GLB',use_selection=True,export_apply=True,
    export_texcoords=False,export_normals=True,export_tangents=False,export_animations=False,
    export_skins=False,export_morph=False,export_lights=False,export_cameras=False,
    export_materials='EXPORT',export_yup=True,export_extras=False,export_vertex_color='NONE')
export_obj.hide_render=True;export_obj.hide_set(True)

# A studio floor is used only for the presentation render, never included in the GLB.
background=mat('Studio background','F5F2EC',.85)
floor=cube('Studio floor',(0,0,-.075),(200,200,.15),background,0);move_collection(floor,studio)

def area(name,loc,power,size,target=(0,0,2.6)):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Large softbox',(-3.5,-4.5,10),950,6)
area('Gentle fill',(5,-1,7),520,5)
area('Soft rim',(0,5,9),800,5)
scene=bpy.context.scene
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.73,.79,.84,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
camera_data=bpy.data.cameras.new('Presentation camera');camera=bpy.data.objects.new('Presentation camera',camera_data);studio.objects.link(camera)
camera.location=(11,-16,11.5);target=Vector((0,0,3.1));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type='ORTHO';camera_data.ortho_scale=10.2;scene.camera=camera
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=72;scene.cycles.use_denoising=True;scene.cycles.adaptive_threshold=.045
scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=1400;scene.render.resolution_y=1400;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.3
# Leave the editable source selected and the studio ready for rendering.
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'marinkina-tower.blend'))
metrics=dict(file_bytes=GLB.stat().st_size,triangles=triangles,mesh_vertices=vertices,materials=len(export_obj.data.materials),textures=0,animations=0,blender=bpy.app.version_string)
(OUT/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
print('MODEL_METRICS',json.dumps(metrics),flush=True)
scene.render.filepath=str(OUT/'preview.png');bpy.ops.render.render(write_still=True)
camera.location=(10,14,9);camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.cycles.samples=48
scene.render.filepath=str(OUT/'preview-side.png');bpy.ops.render.render(write_still=True)
camera.location=(7,-10,7.4);target=Vector((cx,cy,5.75));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();camera_data.ortho_scale=4.6
scene.render.filepath=str(OUT/'preview-roof.png');bpy.ops.render.render(write_still=True)
print('MODEL_COMPLETE',flush=True)
