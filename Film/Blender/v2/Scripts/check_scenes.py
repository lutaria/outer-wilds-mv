import sys,csv,bpy,os,math,hashlib,json
from pathlib import Path
D=Path.cwd();sys.path.insert(0,str(D/'Scripts'))
from cut import shots
src=(D/'../../../Production').resolve();cat={r[0]:r for r in list(csv.reader(open(src/'Assets.csv',encoding='utf-8-sig')))[1:]}
use={};data=[]
for n,m in shots.items():
 bpy.ops.wm.open_mainfile(filepath=str(D/'Scenes'/f'{n}.blend'),load_ui=False);s=bpy.context.scene
 assert (s.frame_start,s.frame_end,s.render.fps)==(1,m['n'],30)
 assert s.camera and s.camera.animation_data and s.camera.animation_data.action
 assert not list(bpy.data.libraries) and not [q for q in bpy.data.images if q.source=='FILE' and not q.packed_file and not Path(bpy.path.abspath(q.filepath)).exists()]
 rigs=[a for a in s.objects if a.type=='ARMATURE' and not a.hide_render]
 for a in rigs:
  role=a.name.split('.')[0];use.setdefault(role,[]).append(m['id'])
 for sample in [1,round(m['n']/2),m['n']]:
  s.frame_set(sample)
  assert all(math.isfinite(x)for a in rigs for b in a.pose.bones for r in b.matrix for x in r)
 data.append([m['id'],n,m['n'],s.camera.name,round(s.camera.data.lens,3),len(rigs),sum(len(a.data.bones)for a in rigs),sum(len(fc.keyframe_points) for a in rigs if a.animation_data and a.animation_data.action for fc in a.animation_data.action.fcurves),sum(q.type=='LIGHT'for q in s.objects),s.cycles.samples,s.render.resolution_x,s.render.resolution_y])
with open('QA/SceneReport.csv','w')as f:
 w=csv.writer(f);w.writerow('Shot Name Duration Camera Lens Rigs Bones PoseFCurveKeys Lights Samples Width Height'.split());w.writerows(data)
with open('Animation/UsedAssets.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['模型','中文','项目内原件','PMX','出现镜号','署名与范围'])
 for role,ids in sorted(use.items()):
  r=cat[role];w.writerow([role,r[1],os.path.relpath((src/r[5]).resolve(),src.parent),os.path.relpath((src/r[6]).resolve(),src.parent),' '.join(sorted(set(ids))),'本地重建／按原作与项目素材使用条件，见 Credits.md'])
print('SCENES',len(data),len(use),set(cat)-set(use),flush=True)
