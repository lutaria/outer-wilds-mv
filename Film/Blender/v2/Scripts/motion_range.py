"""Find sudden FK rotations and camera moves between adjacent in-shot frames."""
import bpy,os,sys,json,csv
import numpy as np
from pathlib import Path
D=Path.cwd();sys.path.insert(0,str(D/'Scripts'))
from cut import shots
cast={m['Actor'] for m in csv.DictReader(open('Animation/Motions.csv',encoding='utf-8-sig'))}
records=[]
for n,m in shots.items():
 bpy.ops.wm.open_mainfile(filepath=str(D/f'Scenes/{n}.blend'),load_ui=False)
 s=bpy.context.scene
 for obj in [s.camera]+[x for x in s.objects if x.type=='ARMATURE' and not x.hide_render and x.name.split('.')[0]in cast]:
  action=obj.animation_data and obj.animation_data.action
  if not action:continue
  groups={}
  for c in action.fcurves:
   path=c.data_path
   if path.endswith('rotation_quaternion') or path.endswith('location'):groups.setdefault(path,{})[c.array_index]=c
  for path,curves in groups.items():
   rot=path.endswith('rotation_quaternion')
   if not rot and obj!=s.camera:continue
   q=np.array([[curves[d].evaluate(j)for d in range(4 if rot else 3)]for j in range(1,m['n']+1)],dtype='f8')
   if rot:
    norm=np.linalg.norm(q,axis=1)
    assert np.all(norm>1e-5),(n,path)
    q=q/norm[:,None]
    dots=np.clip(abs(np.sum(q[1:]*q[:-1],axis=1)),0,1);rate=2*np.rad2deg(np.arccos(dots))
   else:rate=np.linalg.norm(np.diff(q,axis=0),axis=1)
   j=int(rate.argmax())
   records.append([m['id'],n,m['start']+j+1,'camera' if obj==s.camera else 'role',obj.name,path,'deg'if rot else 'm',round(float(rate[j]),5)])
with open('QA/AdjacentMotion.csv','w',encoding='utf-8-sig')as fp:
 w=csv.writer(fp);w.writerow('镜号 镜头 全片帧 类型 对象 通道 单位 最大相邻步长'.split());w.writerows(records)
for mode in ['role','camera']:
 lines=[a for a in records if a[3]==mode and a[-2]=='deg']
 print('CHANNELS',mode,len(lines),flush=True)
 for line in sorted(lines,key=lambda a:-a[-1])[:12]:print('FAST',*line,flush=True)
