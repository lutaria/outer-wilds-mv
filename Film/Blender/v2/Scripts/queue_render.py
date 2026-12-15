"""Resumable Cycles queue. Each camera is an independent blend. No build step here."""
from cut import shots,F
import os,sys,time,datetime,threading,subprocess,concurrent.futures,json,queue,shutil
from pathlib import Path
from PIL import Image
from collections import deque
base=Path.cwd();render=base/'Renders';evidence=base/'QA'
workers=int(os.getenv('LANES','2'))
todo=sys.argv[1:] or list(shots)
def valid(name,mode,thorough=False):
 d=render/mode/name;n=shots[name]['n']
 if not d.is_dir():return False
 if set(s.name for s in d.glob('*.jpg'))!={f'{i:04}.jpg'for i in range(1,n+1)}:return False
 if thorough:
  ok=True
  for f in d.glob('*.jpg'):
   try:
    with f.open('rb')as fh:
     fh.seek(-2,2)
     assert fh.read()==b'\xff\xd9'
    with Image.open(f)as im:assert im.size==(1920,1080)
   except (OSError,AssertionError):
    print('Incomplete frame',f,flush=True);f.rename(f.with_suffix(f'.partial_{int(time.time())}'));ok=False
  return ok
 return True
def run(n):
 t0=time.monotonic();beg=datetime.datetime.now().isoformat(timespec='seconds')
 for attempt in range(3):
  if valid(n,'raw',True):break
  cmd=['Scripts/job.sh','raw',n]
  a=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  if a.returncode:print('RETRY',n,a.returncode,a.stdout[-550:],flush=True);time.sleep(2)
 if not valid(n,'raw',True):raise RuntimeError(n)
 t1=time.monotonic()
 if not valid(n,'grade',True):
  with open('QA/logs/grade_'+n+'.log','a')as log:
   subprocess.run([sys.executable,'Scripts/finish.py','raw',n],stdout=log,stderr=subprocess.STDOUT,check=True)
 assert valid(n,'grade',True)
 t2=time.monotonic();sz=[sum(f.stat().st_size for f in (render/mode/n).glob('*.jpg'))for mode in ['raw','grade']]
 ret={'name':n,'frames':shots[n]['n'],'start':beg,'end':datetime.datetime.now().isoformat(timespec='seconds'),'render_s':round(t1-t0,2),'post_s':round(t2-t1,2),'raw_bytes':sz[0],'grade_bytes':sz[1]}
 print(json.dumps(ret),flush=True)
 with open(evidence/'render.jsonl','a')as log:log.write(json.dumps(ret)+'\n')
 return ret
if __name__=='__main__':
 t=time.monotonic();print('BEGIN',datetime.datetime.now().isoformat(timespec='seconds'),workers,flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers)as pool:
  futures=[pool.submit(run,n) for n in todo];total=0
  for f in concurrent.futures.as_completed(futures):
   total+=f.result()['frames'];dt=time.monotonic()-t;print('STATUS',total,round(dt,2),'remaining estimate',round(dt*(F/total-1)),flush=True)
 print('COMPLETE',total,flush=True)
