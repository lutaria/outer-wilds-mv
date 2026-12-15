import bpy,os,csv,math,sys
from mathutils import Vector
from pathlib import Path
d=Path.cwd(); p=d/'../../../Production'
f=open('QA/inspection.txt','w')
def pr(*a): print(*a,file=f)
def v(x):return tuple(round(a,3)for a in x)
seen=set()
def check(fn):
 bpy.ops.wm.open_mainfile(filepath=str(fn.resolve()))
 s=bpy.context.scene;s.frame_set(1);cam=s.camera
 pr(fn.stem,s.render.engine,len(s.objects),'lights',[(o.name,round(o.data.energy,2),v(o.location))for o in s.objects if o.type=='LIGHT'],'cam',cam and (v(cam.matrix_world.translation),v(cam.rotation_euler),cam.data.lens),s.view_settings.view_transform, s.world and [(n.type)for n in s.world.node_tree.nodes] if s.world and s.world.node_tree else '',[(i.name, i.size[:],bool(i.packed_file))for i in bpy.data.images if i.source=='FILE'],len(bpy.data.libraries))
 for o in s.objects:
  if o.type!='ARMATURE' or o.name.split('.')[0] in seen:continue
  seen.add(o.name.split('.')[0]);pr(o.name,v(o.scale),len(o.children),'bounds',[(c.name,len(c.data.vertices),v(c.bound_box[0]),v(c.bound_box[6])) for c in o.children if c.type=='MESH'][:3])
  pr('mat',[m.name for c in o.children if c.type=='MESH' for m in c.data.materials][:64])
  pr('bones',' '.join(b.name+str(v(b.head_local)) for b in o.data.bones))
  pr('moving',list(set(fc.data_path.split('"')[1]for fc in o.animation_data.action.fcurves if '"' in fc.data_path and max(k.co.y for k in fc.keyframe_points)-min(k.co.y for k in fc.keyframe_points)>.001)) if o.animation_data and o.animation_data.action else [])
for i in range(1,10):check(p/f'Scenes/S0{i}.blend')
for row in list(csv.reader(open(p/'Assets.csv',encoding='utf-8-sig')))[1:]:
 for file in [row[5],row[6],row[9]]:
  with open(p/file,'rb') as inp:assert b'git-lfs.github' not in inp.read(80),file
 if row[0] not in seen:check(p/row[5])
pr('assets',len(seen));f.close()
