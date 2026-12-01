"""Обратный импорт готового GLB и короткий обзор вращения."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).resolve().parent
# Source geometry is removed only from this temporary process, never from the .blend file.
for name in ['MODEL · Marinkina tower','EXPORT · joined by material']:
 collection=bpy.data.collections.get(name)
 if collection:
  for obj in list(collection.objects):bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(OUT/'marinkina-tower.glb'))
meshes=[obj for obj in bpy.context.selected_objects if obj.type=='MESH']
triangles=0
points=[]
for obj in meshes:
 obj.data.calc_loop_triangles();triangles+=len(obj.data.loop_triangles)
 points.extend(obj.matrix_world@v.co for v in obj.data.vertices)
expected=json.loads((OUT/'metrics.json').read_text())['triangles']
assert meshes and triangles==expected
bounds={'min':[min(p[i] for p in points) for i in range(3)],'max':[max(p[i] for p in points) for i in range(3)]}
# Inspect the actual exported mesh around the former open joint at every angle.
# Rays stop before the centre: a missing core cannot pass by hitting the far side.
depsgraph=bpy.context.evaluated_depsgraph_get();sample_count=0
for row in range(18):
 z=4.64+row*.02
 for step in range(120):
  angle=step*2*math.pi/120;normal=Vector((math.cos(angle),math.sin(angle),0))
  origin=Vector((-1.18,.35,z))+normal*2
  hit,loc,face_normal,index,obj,matrix=bpy.context.scene.ray_cast(depsgraph,origin,-normal,distance=.96)
  assert hit and obj in meshes, f'Open gallery joint: z={z}, angle={angle}'
  sample_count+=1
report={'imported_meshes':len(meshes),'triangles':triangles,'world_bounds':bounds,'roundtrip':'passed','continuous_gallery_joint_rays':sample_count,'triangle_budget_15000':triangles<=15000}
assert report['triangle_budget_15000']
(OUT/'roundtrip-check.json').write_text(json.dumps(report,indent=2)+'\n')
print('ROUNDTRIP_PASSED',report,flush=True)
scene=bpy.context.scene
# Still views also come from the imported GLB, not just the editable source.
camera=scene.camera
for name,position,target,scale,resolution,samples in [
 ('preview.png',(11,-16,11.5),(0,0,3.1),10.2,1400,72),
 ('preview-side.png',(10,14,9),(0,0,3.1),10.2,1100,48),
 ('preview-roof.png',(7,-10,7.4),(-1.18,.35,5.75),4.6,1100,48)]:
 camera.location=position;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.ortho_scale=scale
 scene.render.resolution_x=resolution;scene.render.resolution_y=resolution;scene.render.resolution_percentage=100
 scene.cycles.samples=samples;scene.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
camera.data.ortho_scale=10.2
scene.render.resolution_x=600;scene.render.resolution_y=600;scene.render.resolution_percentage=100
scene.cycles.samples=24;scene.cycles.adaptive_threshold=.08
scene.render.threads_mode='FIXED';scene.render.threads=8
frames=OUT/'turntable-frames';frames.mkdir(exist_ok=True)
camera=scene.camera;target=Vector((0,0,3.1));radius=math.hypot(11,16);start=math.atan2(-16,11)
for frame in range(16):
 angle=start+frame*2*math.pi/16
 camera.location=(radius*math.cos(angle),radius*math.sin(angle),11.5)
 camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(frames/f'{frame:02d}.png')
 bpy.ops.render.render(write_still=True)
 print('TURNTABLE_FRAME',frame+1,'/16',flush=True)
print('TURNTABLE_COMPLETE',flush=True)
