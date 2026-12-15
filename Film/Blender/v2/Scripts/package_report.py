"""Prepare local, portable release checksums and basic measurements. No files are uploaded."""
import csv,subprocess,hashlib,os,json,sys,datetime,re
from pathlib import Path
from PIL import Image
from cut import shots,F
now=datetime.datetime.now().astimezone()
q=Path('QA')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def size(p):return int(subprocess.check_output(['du','-sB1',p],text=True).split()[0])
def assets():
 things=[Path('out-wilds-mv-v2.blend'),Path('Audio/Answer.wav'),Path('README.md'),Path('Credits.md')]
 for d,pattern in [('Output','*'),('Output/Stills','*'),('Animation','*'),('Animation/VMD','*.vmd'),('Scenes','*.blend'),('Renders/grade','*/*.jpg'),('Scripts','*.py'),('Scripts','*.sh'),('Scripts','*.txt'),('Audio','*.csv'),('Audio','*.wav'),('Audio','*.json')]:
  things.extend(p for p in Path(d).glob(pattern)if p.is_file())
 return sorted(set(things))
def checksums():
 items=assets();assert len(list(Path('Output/Stills').glob('*.png')))==24
 for p in Path('Output/Stills').glob('*.png'):
  with Image.open(p) as im:assert im.size==(1920,1080)
 with open(q/'checksums.sha256','w')as f:
  for p in items:f.write(f'{sha(p)}  {p.as_posix()}\n')
 print('hashed',len(items))
def metrics():
 records=[json.loads(q)for q in Path('QA/render.jsonl').read_text().splitlines()]
 latest={r['name']:r for r in records}
 assert set(latest)==set(shots) and sum(z['frames']for z in latest.values())==F
 for n in latest:
  frames=sorted((Path('Renders/grade')/n).glob('*.jpg'))
  assert len(frames)==shots[n]['n'],n
  assert (Path('Scenes')/(n+'.blend')).stat().st_mtime <= min(f.stat().st_mtime for f in frames)+2,n
 with open(q/'ShotTimes.csv','w',encoding='utf-8-sig')as f:
  w=csv.DictWriter(f,fieldnames=['id',*records[0]]);w.writeheader()
  for n,s in shots.items():w.writerow({'id':s['id'],**latest[n]})
 beg=datetime.datetime.fromisoformat(Path('QA/begin_raw.txt').read_text().strip());end=max(datetime.datetime.fromisoformat(z['end']).astimezone() for z in records)
 dt=round((end-beg).total_seconds(),1)
 result={'checked':now.isoformat(timespec='seconds'),'start':beg.isoformat(),'end':end.isoformat(),'elapsed_s':dt,'delivered_fps':round(F/dt,4),'renders_including_retake':sum(z['frames']for z in records),'raw_bytes_final':sum(z['raw_bytes'] for z in latest.values()),'grade_bytes_final':sum(z['grade_bytes']for z in latest.values())}
 paths=['Renders/pre','Renders/raw','Renders/grade','Renders/cut','Scenes','Working','Animation','Scripts','Audio','QA','Temp','Output','out-wilds-mv-v2.blend','.']
 result['disk_allocated_bytes']={p:size(p)for p in paths if Path(p).exists()}
 result['file_bytes']={f.name:f.stat().st_size for f in Path('Output').glob('*')if f.is_file()}
 gp=list(csv.reader(open('QA/gpu.log')))[1:]
 for k,id in [('usage_percent',2),('memory_MiB',3),('temperature_C',5)]:
  v=[float(r[id].strip().split()[0])for r in gp if len(r)>id and r[id].strip()[0].isdigit()]
  if v:result[k]=dict(samples=len(v),max=max(v),mean=round(sum(v)/len(v),2))
 json.dump(result,open(q/'Production.json','w'),indent=1,ensure_ascii=False)
 print(result,flush=True)
def links():
 bad=[]
 for md in map(Path,['README.md','Credits.md','QA/Report.md','QA/Previs.md']):
  if not md.exists():bad.append(str(md));continue
  from urllib.parse import unquote
  for tag in re.findall(r'\]\(([^)]+)\)',md.read_text()):
   if tag.startswith('https://'):continue
   if not (md.parent/unquote(tag)).exists():bad.append((str(md),tag))
 print('Unresolved local links',bad);assert not bad
if __name__=='__main__':
 if 'links'in sys.argv:links()
 elif 'metrics'in sys.argv:metrics()
 else:checksums();metrics();links()
