"""Report only inspected manifests from this task and the current job's own log."""
from pathlib import Path
import re,sys,json,datetime,time,collections
W=Path(__file__).resolve().parents[1]
T=Path('/mnt/e/H3-Local/Tela-WSL')
def progress():
 logs=W/'QA/Logs'
 records=list(sorted(W.glob('Runs/*/run.json')))
 tags=[(m[1],p) for p in sorted(logs.glob('*.log'),key=lambda p:p.stat().st_mtime) for m in re.finditer(r'WSL job (tv-[0-9a-z_]+)\.',p.read_text(errors='ignore'))]
 if tags:
  job,log=tags[-1];tmp=T/'tmp'/job/'results';manifest=tmp/'run.json'
  if manifest.exists() and not any(job in str(r) for r in records):records.append(manifest)
  print(datetime.datetime.now().isoformat(timespec='seconds'),log.stem,job,'\n'+'\n'.join(log.read_text().splitlines()[-3:])[-380:])
  host=T/'logs'/(job+'.host.csv')
  if host.exists():print('last host',host.read_text().splitlines()[-1][:70])
  if (tmp/'tela.log').exists():print((tmp/'tela.log').read_text().splitlines()[-1][:220])
 print((logs/'host-wait.csv').read_text().splitlines()[-1])
 clips=[];starts=[];batches=0;cache=collections.defaultdict(list)
 for p in records:
  obj=json.loads(p.read_text())
  if 'startup_s' in obj:starts.append(obj['startup_s'])
  for c in obj['clips']:
   clips.append(c);cache[str(c['metrics'].get('cache_hit'))].append(c['request_s'])
  if obj['clips']:batches+=1
 print('validated',len(clips),'raw seconds',len(clips)*5,'batches',batches,'startup_s',sum(starts),'request_s',round(sum(c['request_s'] for c in clips),1),'trim_s',round(sum(c['trim_s'] for c in clips),2),'cache/mean seconds',[(k,len(v),round(sum(v)/len(v),1)) for k,v in cache.items()])
 return len(clips)
if __name__=='__main__':progress()
