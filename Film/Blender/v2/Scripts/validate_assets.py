"""Check only the declared inputs and the completed motion interchange."""
from pathlib import Path
import csv,json,hashlib
from cut import shots,F,tc
A=Path('Animation')
rows=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
D=Path('../../..').resolve()
def hashpath(f):
 with f.open('rb')as stream:
  assert b'git-lfs.github' not in stream.read(80),f
  stream.seek(0)
  return hashlib.file_digest(stream,'sha256').hexdigest()
def inputs():
 paths=[]
 for r in rows(A/'UsedAssets.csv'):
  for k in ['项目内原件','PMX']:paths.append(D/r[k])
 for n in range(1,10):
  file=D/f'Production/Scenes/S0{n}.blend';paths.append(file)
  copy=Path(f'Working/S0{n}.blend')
  if copy.exists():assert hashpath(file)==hashpath(copy)
 for i in [6,13,15]:
  for typ,ext in [('midi','mid'),('mp3','mp3')]:
   paths.append(next((D/f'Music/MikoWorks/{typ}').glob(f'{i}. *.{ext}')))
 paths.extend(D/p for p in ['Sound/fire.wav','Sound/ScatterNoise1.mp3','Reference/Shot-References/Nomai-Coordinates.svg'])
 with open('QA/Inputs.csv','w',encoding='utf-8-sig')as f:
  w=csv.writer(f);w.writerow(['项目内源路径','字节数','SHA256'])
  for p in sorted(set(paths)):w.writerow([p.relative_to(D),p.stat().st_size,hashpath(p)])
 print('No pointer files. Declared assets, PMXs, scenes and sound sources',len(set(paths)))
def verify():
 t=0;cut=rows(A/'Cut.csv');sc=rows('QA/SceneReport.csv')
 assert len(cut)==len(sc)==len(shots)==72
 for (n,m),r,z in zip(shots.items(),cut,sc):
  assert m['start']==int(r['首帧'])==t+1
  assert r['入点']==tc(t) and z['Name']==n and int(z['Duration'])==m['n']
  t+=m['n']
  assert m['end']==int(r['末帧'])==t and r['出点不含']==tc(t)
  assert (Path('Scenes')/r['文件']).exists()
 assert t==F==8340
 mv=rows(A/'Motions.csv');q=rows('QA/VMD.csv');byid={x['name']:x for x in q}
 assert len(mv)==len(q)==len(byid)==len(list((A/'VMD').glob('*.vmd')))
 for m in mv:
  n=m['Scene'];s=shots[n];v=byid[m['Instance']]
  assert (A/m['PMX']).is_file() and (A/m['VMD']).is_file()
  assert [int(m[k])for k in ['GlobalIn','GlobalLast','VMDIn','VMDLast','BlenderIn','BlenderLast']]==[s['start'],s['end'],0,s['n']-1,1,s['n']]
  assert float(v['first'])==1 and float(v['last'])==s['n'] and v['ok']=='True'
 result={'timeline_frames':t,'scenes':len(sc),'working_assets':len(rows(A/'UsedAssets.csv')),'vmd_files':len(mv),'actors':sorted(set(r['Actor'] for r in mv)),'sampled_poses':sum(int(x['samples']) for x in q),'bound':.0001,'max_quaternion_component':max(float(x['max_quat'])for x in q),'max_position_component':max(float(x['max_pos'])for x in q),'scene_pose_keys':sum(int(r['PoseFCurveKeys'])for r in sc)}
 json.dump(result,open('QA/Interchange.json','w'),indent=2);print(result)
if __name__=='__main__':inputs();verify()
