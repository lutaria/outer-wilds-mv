"""Directed distances from the moving lower surface of fingers to the playing surface."""
import bpy,sys,csv
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path('Scripts').resolve()))
from cut import shots
from ensemble import performance
from statistics import median
def depth(a,side,targets,dg):
 fingers=[o for o in a.children if o.type=='MESH'and any(x in o.name for x in [side+z for z in ['手首','人指','親指','中指','薬指','小指']])]
 v=[];fs=[]
 for o in targets:
  b=o.evaluated_get(dg);M=b.matrix_world;idx=len(v);v.extend(M@x.co for x in b.data.vertices);fs.extend([i+idx for i in q.vertices] for q in b.data.polygons)
 surf=BVHTree.FromPolygons(v,fs);dist=[]
 for o in fingers:
  ff=o.evaluated_get(dg);M=ff.matrix_world
  for q in ff.data.vertices:
   vt=M@q.co;z=vt.z;vt.z+=.5
   p=surf.ray_cast(vt,(0,0,-1),1.)[0]
   if p:dist.append((round(1000*(z-p.z),3),o.name))
 return min(dist)if dist else (1000,'outside')
samples=[]
def inspect(n):
 bpy.ops.wm.open_mainfile(filepath=str(Path('Scenes',n+'.blend').resolve()),load_ui=False)
 s=bpy.context.scene;B=bpy.data.objects;m=shots[n]
 for role in ['Chert','Solanum']:
  a=B[role+'.Rig']
  targets=([o for o in B['Resonator'].children if o.name.startswith('Block')]if role=='Solanum'else [o for o in a.children if '楽器'in o.name and o.type=='MESH'])
  ds=[]
  for i,(x,_,_,v)in enumerate(performance()[role]):
   fr=round(x*30)+221*30+1;local=fr-m['start']+1
   if local<1 or local>m['n']:continue
   side='右'if role=='Solanum'or i%2==0 else '左'
   s.frame_set(local);dg=bpy.context.evaluated_depsgraph_get()
   dist,who=depth(a,side,targets,dg);samples.append([n,role,i,fr,local,side,round(v,4),who,dist])
   ds.append(dist)
  if ds:print('RANGE',n,role,len(ds),min(ds),round(median(ds),2),max(ds),flush=True)
names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['banjo','drum','flute','harp','whistle','keys','cello','circle','spark']
for n in names:inspect(n)
with open('QA/Strikes.csv','w',encoding='utf-8-sig')as out:
 w=csv.writer(out);w.writerow('镜名 角色 音符序号 全片帧 镜内帧 左右手 力度 部件 最低点距接触面毫米'.split());w.writerows(samples)
