"""Nearest surface distances at selected beats. Contact vs silhouette judged together."""
import sys,bpy,os,re,csv,math,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from statistics import median
from collections import defaultdict
D=Path.cwd();sys.path.insert(0,str(D/'Scripts'))
from cut import shots
from ensemble import performance
data=[];checks=defaultdict(list)
def test(n,role,hand,goal,part,frm):
 checks[n].append((role,hand,goal,part,frm))
for n in ['choice','meet','doubt','release','palms','peace']:
 test(n,'Prisoner','右','Prisoner','提灯',[.03,.24,.49,.68,.87,.99])
test('choice','Prisoner','左','button','', [.66,.68,.70,.72,.74,.76,.78,.8,.83])
test('translate','Hatchling','右','Reader','全ての親',[.03,.28,.5,.76,.94])
test('reply','Solanum','左','Solanum','杖',[.03,.28,.5,.76,.94])
test('tablet','HatchlingSuit','右','Tablets','石板4',[.01,.16,.28,.51,.59,.7])
test('take','HatchlingSuit','右','Binary','全ての親',[.27,.43,.47,.58,.64,.79,.88,.95])
test('fit','HatchlingSuit','右','Binary','全ての親',[.03,.24,.35,.46,.55,.63,.74])
test('input','HatchlingSuit','右','Coordinates','座標台',[.1,.15,.19,.23,.34,.48,.58])
test('take','HatchlingSuit','右','Binary','Grip',[.27,.43,.47,.58,.64,.79,.88,.95])
test('fit','HatchlingSuit','右','Binary','Grip',[.03,.24,.35,.46,.55,.63,.74])
test('input','HatchlingSuit','右','Touch stylus','',[.14,.16,.19,.21,.23,.28])
test('palms','HatchlingSuit','右','Prisoner','左手首',[.19,.35,.51,.67,.8,.97])
for n,who in [('banjo','Riebeck'),('flute','Gabbro'),('harp','Feldspar')]:
 for side in ['右','左']:test(n,who,side,who,'楽器',[.01,.15,.31,.44,.6,.83,.94])
for side,part in [('右','弓'),('弓','弦楽器'),('左','弦楽器')]:
 test('cello','Cellist',side,'Cellist',part,[i/16 for i in range(17)])
for j,(t,du,p,v) in enumerate(performance()['Chert']):
 sec=221+t-(shots['drum']['start']-1)/30
 if 0<=sec<shots['drum']['n']/30:test('drum','Chert','右'if j%2==0 else '左','Chert','楽器',[sec*30/(shots['drum']['n']-1)])
test('keys','Solanum','右','board','',[.02,.13,.38,.43,.56,.7,.88,.96])
def handgroup(a,side):
 return [o for o in a.children if o.type=='MESH'and any(x in o.name for x in [side+z for z in ['手首','人指','親指','中指','薬指','小指']])]
def vpos(o,dg,face=False):
 a=o.evaluated_get(dg);mat=a.matrix_world;v=[mat@v.co for v in a.data.vertices]
 return (v,[tuple(f.vertices)for f in a.data.polygons]) if face else v
for n,cs in checks.items():
 bpy.ops.wm.open_mainfile(filepath=str(D/f'Scenes/{n}.blend'),load_ui=False)
 s=bpy.context.scene;B=bpy.data.objects
 for role,side,tar,p,ts in cs:
  a=B[role+'.Rig']
  fingers=handgroup(a,side)if side!='弓'else [o for o in a.children if '弓' in o.name]
  if tar=='Touch stylus':objects=[B[tar]]
  elif tar=='button':objects=[o for o in s.objects if o.type=='MESH' and o.name.startswith('Ember')and o.animation_data]
  elif tar=='board':objects=[o for o in B['Resonator'].children if o.name.startswith('Block')]
  else:objects=[o for o in B[tar+'.Rig'].children if (p in o.name or (p=='Grip' and 'grip'in o.name)) and o.type=='MESH']
  if not fingers or not objects:print('NO MESH',n,side,p,len(fingers),len(objects));continue
  for u in ts:
   j=max(1,min(s.frame_end,1+round((s.frame_end-1)*u)));s.frame_set(j)
   dg=bpy.context.evaluated_depsgraph_get();ds=[]
   vv=[v for f in fingers for v in vpos(f,dg)]
   for o in objects:
    vs,fs=vpos(o,dg,True);tree=BVHTree.FromPolygons(vs,fs)
    ds.append(min(tree.find_nearest(v)[3]for v in vv))
    if side=='弓' or p=='Grip' or tar=='Touch stylus':
     for ff in fingers:
      v,f=vpos(ff,dg,True)
      if len(tree.overlap(BVHTree.FromPolygons(v,f))):ds.append(0.)
   data.append([n,shots[n]['start']+j-1,role,side,tar,p,round(min(ds)*1000,3)])
with open('QA/Contacts.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow('镜头 全片帧 人物 手或弓 目标 目标部件 表面间隙估计毫米'.split());w.writerows(data)
g=defaultdict(list)
for line in data:g[tuple([line[0],*line[2:6]])].append(line[-1])
for k,v in g.items():print('DIST',k,len(v),min(v),round(median(v),2),max(v),flush=True)
