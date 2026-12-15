import bpy,sys,os
from mathutils import Vector as V
from pathlib import Path
sys.path.insert(0,str(Path('Scripts').resolve()))
from cut import shots
from ensemble import performance
s=bpy.context.scene;B=bpy.data.objects;board=B['Resonator'];a=B['Solanum.Rig'];mx=board.matrix_world.inverted()
print('KEYBOARD',tuple(board.location))
print('OFFSET',[(o.name,tuple(o.location),tuple(o.scale))for o in board.children][:3])
fingers=[o for o in a.children if o.type=='MESH'and any(x in o.name for x in ['右'+z for z in ['人指','親指','中指','薬指','小指']])]
n=s.name.split()[-1]
hits=[round((221+x)*30)-shots[n]['start']+2 for x,d,p,v in performance()['Solanum']]
for i in range(1,s.frame_end+1):
 if i%8!=1 and i not in hits:continue
 s.frame_set(i);dg=bpy.context.evaluated_depsgraph_get()
 pos=[]
 for o in fingers:
  e=o.evaluated_get(dg);w=mx@e.matrix_world;pts=[w@v.co for v in e.data.vertices]
  pos.extend((v.z,v.x,v.y,o.name)for v in pts if abs(v.y)<.132 and abs(v.x)<.225)
 if pos:
  z,x,y,who=min(pos);print('GAP',n,i,round(1000*(z-.023),2),round(x,3),round(y,3),who,'HIT'if i in hits else '')
 else:print('MISS',n,i,'HIT'if i in hits else '')
