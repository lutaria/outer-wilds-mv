import bpy,sys,os
from mathutils import Vector as V
from pathlib import Path
sys.path.insert(0,str(Path('Scripts').resolve()))
from cut import shots
from ensemble import performance
s=bpy.context.scene;B=bpy.data.objects;a=B['Chert.Rig'];mx=a.matrix_world.inverted()
body=next(o for o in a.children if o.type=='MESH'and '楽器' in o.name)
fingers={side:[o for o in a.children if o.type=='MESH'and any(x in o.name for x in [side+z for z in ['手首','人指','親指','中指','薬指','小指']])]for side in ['右','左']}
n=s.name.split()[-1]
hits={round((221+x)*30)-shots[n]['start']+2:('右'if i%2==0 else '左')for i,(x,d,p,v)in enumerate(performance()['Chert'])}
def verts(o,dg):
 e=o.evaluated_get(dg);w=mx@e.matrix_world;return [w@v.co for v in e.data.vertices]
def bounds(vs):return [(round(min(v[i]for v in vs),4),round(max(v[i]for v in vs),4))for i in range(3)]
for i in range(1,s.frame_end+1):
 if i%12!=1 and i not in hits:continue
 s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get();bb=bounds(verts(body,dg))
 if i==1:print('DRUM',bb)
 for side in fingers:
  hand=bounds([v for o in fingers[side]for v in verts(o,dg)])
  if side==hits.get(i)or i<=14:print('GAP',n,i,side,round(1000*(hand[2][0]-bb[2][1]),3),hand,'HIT'if side==hits.get(i)else '')
