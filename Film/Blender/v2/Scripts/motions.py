"""Dense FK interchange at 30fps. No IK or camera approximation."""
import os,sys,csv,json,bpy,math,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from bl_ext.user_default.mmd_tools.core import vmd
from bl_ext.user_default.mmd_tools.core.vmd.importer import BoneConverter
D=Path.cwd();P=(D/'../../../Production').resolve();A=D/'Animation'; (A/'VMD').mkdir(exist_ok=True)
sys.path.insert(0,str(D/'Scripts'));from cut import shots
pmxs={a[0]:(P/a[6]).resolve()for a in list(csv.reader(open(P/'Assets.csv',encoding='utf-8-sig')))[1:]}
actors='Resident Prisoner Nomai Solanum Hatchling HatchlingSuit Cellist Chert Riebeck Gabbro Feldspar Esker'.split()
def basis(b,quat,loc):
 q=b.bone.matrix_local.to_quaternion();return [*(q@quat@q.inverted()).normalized(),*(q@loc)]
def export(names):
 (D/'Temp').mkdir(exist_ok=True)
 rows=[]
 for n in names:
  s=shots[n];bpy.ops.wm.open_mainfile(filepath=str(D/f'Scenes/{n}.blend'));sc=bpy.context.scene
  for a in sc.objects:
   if a.type!='ARMATURE' or a.hide_render or (role:=a.name.split('.')[0]) not in actors:continue
   if not a.animation_data or not a.animation_data.action:continue
   act=a.animation_data.action;curves={(f.data_path,f.array_index):f for f in act.fcurves};channels=sorted({f.data_path.split('"')[1]for f in act.fcurves if f.data_path.startswith('pose.bones') and not f.data_path.endswith('scale')})
   if not channels:continue
   stem=s['id']+'_'+n+'_'+a.name.replace('.Rig','');out=A/'VMD'/(stem+'.vmd')
   mf=vmd.File();mf.header=vmd.Header();mf.header.model_name=role;mf.boneAnimation=vmd.BoneAnimation()
   sample=sorted(set([1,s['n'],*np.round(np.linspace(1,s['n'],9)).astype(int).tolist()]))
   track={};inter=[20]*8+[107]*8;interp=tuple(x for i in range(4)for x in (inter[i:]+[0]*i))
   for bone in channels:
    bb=a.pose.bones[bone];cv=BoneConverter(bb,12.5,invert=True);keys=mf.boneAnimation[bone];track[bone]=[]
    fs=[curves.get((f'pose.bones["{bone}"].'+pr,j))for pr,dim in [('location',3),('rotation_quaternion',4)]for j in range(dim)];prev=None
    for i in range(1,s['n']+1):
     arr=[f.evaluate(i)if f is not None else float(idx==3) for idx,f in enumerate(fs)]
     pos=V(arr[:3]);q=Q(arr[3:]).normalized()
     if i in sample:track[bone].append(basis(bb,q,pos))
     key=vmd.BoneFrameKey();key.frame_number=i-1;key.interp=interp;key.location=cv.convert_location(pos)
     rot=cv.convert_rotation([q.x,q.y,q.z,q.w])
     if prev and rot.dot(prev)<0:rot.negate()
     prev=rot;key.rotation=(rot.x,rot.y,rot.z,rot.w);keys.append(key)
   mf.save(filepath=str(out))
   np.savez_compressed(D/'Temp'/f'{stem}.npz',frames=sample,**track)
   rows.append([s['id'],n,role,stem,os.path.relpath(pmxs[role],A),'VMD/'+out.name,s['start'],s['end'],0,s['n']-1,1,s['n'],len(channels),*a.location,math.degrees(a.rotation_euler.z),a.scale.x])
   print('EXPORTED',stem,s['n'],len(channels),flush=True)
 with open(A/'Motions.csv','w',encoding='utf-8-sig')as f:
  w=csv.writer(f);w.writerow('Shot Scene Actor Instance PMX VMD GlobalIn GlobalLast VMDIn VMDLast BlenderIn BlenderLast Channels X Y Z YawDeg Scale'.split());w.writerows(rows)
def verify():
 rows=list(csv.DictReader(open(A/'Motions.csv',encoding='utf-8-sig')));z=[]
 for role in actors:
  rr=[r for r in rows if r['Actor']==role]
  if not rr:continue
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
  bpy.ops.mmd_tools.import_model(filepath=str(pmxs[role]),scale=.08,types={'MESH','ARMATURE'},clean_model=False,remove_doubles=False,fix_bone_order=False,rename_bones=False,log_level='ERROR',save_log=False)
  sc=bpy.context.scene;a=next(obj for obj in sc.objects if obj.type=='ARMATURE')
  for c in a.children_recursive:
   if c.type=='MESH':c.hide_set(True)
  for row in rr:
   stem=row['Instance'];npz=np.load(D/'Temp'/f'{stem}.npz');keys=[n for n in npz if n!='frames'];target={n:npz[n]for n in keys}
   bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=a;a.select_set(True);a.animation_data_clear();sc.frame_set(1)
   for b in a.pose.bones:b.matrix_basis=M.Identity(4)
   bpy.ops.mmd_tools.import_vmd(filepath=str(A/row['VMD']),scale=.08,margin=0,rename_bones=False,use_pose_mode=False,use_mirror=False,update_scene_settings=False,create_new_action=True,use_nla=False,log_level='ERROR',save_log=False)
   errp=0;errq=0;action=a.animation_data.action
   for j,idx in enumerate(npz['frames']):
    sc.frame_set(int(idx))
    for bn in keys:
     b=a.pose.bones[bn];v=basis(b,b.rotation_quaternion,b.location);ref=target[bn][j];errp=max(errp,max(abs(v[i]-ref[i])for i in range(4,7)));errq=max(errq,min(max(abs(v[i]-sg*ref[i])for i in range(4))for sg in [-1,1]))
   fr=list(action.frame_range);ok=(fr==[1.,float(row['BlenderLast'])]and errp<1e-4 and errq<1e-4)
   z.append([stem,*fr,len(keys),len(npz['frames']),errp,errq,ok]);print('CHECK',z[-1],flush=True)
 with open('QA/VMD.csv','w')as f:
  w=csv.writer(f);w.writerow('name first last channels samples max_pos max_quat ok'.split());w.writerows(z)
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='export':export(args[1:]or list(shots))
else:verify()
