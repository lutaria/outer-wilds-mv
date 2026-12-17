"""Assembler. All human frame numbers one-based inclusive. TC OUT is exclusive."""
import json, csv, os, sys
from pathlib import Path
W=Path(__file__).resolve().parents[1]
os.chdir(W)
def tc(k):
 return '%02d:%02d:%02d:%02d'%(k//108000,k//1800%60,k//30%60,k%30)
def source(n):
 # Sample near the centre of the display interval. Ties alternate according to absolute PTS.
 return ((2*n+1)*2)//5
def loadrows():
 start=0
 for row in csv.DictReader(open('Edit/Director.psv',encoding='utf8'),delimiter='|'):
  units=[(row['id'],row['id'],row['out_s'],row['task'])]
  if row['id']=='B9':
   units=[('B9','B9v3',32.06666667,'两副手掌推上断角者的背'),('B9a','B9',33.8,'守卫离开，木门关上')]
  if row['id']=='B11a':units=[('B11a','B3',row['out_s'],row['task'])]
  if row['id']=='D3':
   units=[('D3','D3',56.4,'交出双螺旋核心'),('D3b','D3',57.8,'环座与记忆面具')]
  if row['id']=='D6':
   units=[('D6','D6',63.5,'双尾的闯入者'),('D6b','D6',65,'冰核破裂，幽灵物质喷出')]
  if row['id']=='V2':
   units=[('V2','V2',121.97,'双手握紧环座内的跃迁核心'),('V2a','V2',124,'举出核心，面具暗下')]
  if row['id']=='R5':
   units=[('R5a','C1',105.96666667,'投影里第一双接收信号的手'),('R5b','D3',106.93333333,'投影里传递核心的两代人'),('R5c','L1',108.63333333,'投影里来到这里的后来者')]
  for tag,org,t,task in units:
   end=round(float(t)*30);a=source(start);b=source(end-1)
   yield dict(id=tag,act=row['act'],src_id=org,first=start+1,last=end,tc_in=tc(start),tc_out=tc(end),frames=end-start,src_n=b-a+1,task=task,**{k:row[k] for k in ['start','look','action','end','camera','sound','music','join']})
   start=end
 assert start==5100
def readcsv(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def savecsv(path,rows):
 with open(path,'w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def reference_path(path):
 # Keep the original manifests intact when reopening the project in a different checkout.
 for prefix in ('/outer-wilds-mv/', '/outer-wilds-mmd/'):
  _,mark,rel=path.partition(prefix)
  if mark:
   if rel.startswith('Film/Tela/') and Path(rel).parent.name=='Refs':
    return str(Path('Refs')/Path(rel).name)
   return os.path.relpath(W.parents[2]/rel,W)
 return os.path.relpath(path,W)
def index():
 shots={}
 for p in sorted(W.glob('Runs/*/run.json')):
  data=json.loads(p.read_text())
  for clip in data['clips']:
   rec={k:clip[k] for k in ['seed','request_s','trim_s']}
   rec.update(file=str((p.parent/clip['file']).relative_to(W)),manifest=str(p.relative_to(W)),refs=' | '.join(reference_path(x) for x in data['inputs']),prompt=data['prompts'][clip['shot']-1].strip(),version=data['version'],options=' '.join(data['flags'])+' --cfg 1',cache=str(clip.get('metrics',{}).get('cache_hit','')))
   assert str(clip['seed']) not in shots
   shots[str(clip['seed'])]=rec
 return shots
def build():
 rows=list(loadrows()); pool=index()
 choices={x['id']:x for x in readcsv('Edit/Select.csv')} if Path('Edit/Select.csv').is_file() else {}
 bysrc={}
 for e in rows:bysrc.setdefault(e['src_id'],[]).append(e)
 for es in bysrc.values():
  left=120-sum(e['src_n'] for e in es);assert left>=0
  start=left//2+1
  for e in es:
   pick=choices.get(e['id'],choices.get(e['src_id'],{}))
   clip=pool[pick['seed']] if pick else {}
   n=int(pick.get('in24') or start) if e['id'] in choices else start
   t=n+e['src_n']-1
   assert n>0 and t<=120,(e['id'],n,t)
   e.update(src_first=n,src_last=t,fit=pick.get('fit','crop') or 'crop',grade=pick.get('grade','') or ['','forest','forest','vessel','vessel','relic','relic','memory','vessel','embers'][int(e['act'])],audio='discard camera audio | Audio/Mix.wav',reason=pick.get('reason',''),**{key:clip.get(key,'') for key in ['file','seed','manifest','refs','prompt','version','options','request_s','trim_s','cache']})
   start=t+1
 used=set()
 for e in rows:
  if e['file']:
   for f in range(e['src_first'],e['src_last']+1):
    pair=(e['file'],f)
    assert pair not in used,(e['id'],pair)
    used.add(pair)
 savecsv('Edit/Cuts.csv',rows)
 rejects={r['seed']:r['decision'] for r in readcsv('Edit/Rejected.csv')}
 catalog=[]
 for seed,p in pool.items():
  usedby=[e for e in rows if str(e['seed'])==seed]
  catalog.append(dict(**p,selected=' '.join(e['id'] for e in usedby),decision=' / '.join(e['reason'] for e in usedby) or rejects.get(seed,'待选')))
 if catalog:savecsv('Edit/Candidates.csv',catalog)
 print(len(rows),'cuts,',len(bysrc),'sources,',sum(e['frames'] for e in rows),'frames,',sum(e['src_n'] for e in rows),'native samples incl. boundary frames,',len(used),'selected.')
if __name__=='__main__':build()
