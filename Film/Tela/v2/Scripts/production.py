"""Drain the remaining reference pairs. If an actual render is stopped, keep every verified take.
Wait for the native guard's resource limits before submitting a new job. No guard modification."""
from prep import *
import subprocess as sp,time,datetime,fcntl,os
def run():
 for s in rows(E/'Cuts.csv'):
  shot=s['shot']
  if s['raw']:continue
  while True:
   receipts=[json.loads(p.read_text()) for p in (Q/'Batches').glob(shot+'-v??.json')]
   need=2-sum(len(r['seeds']) for r in receipts)
   if need<=0:break
   version=1+max([0]+[r['revision'] for r in receipts])
   tag=shot+'-v%02d'%version;log=Q/'Batches'/(tag+'.txt');n=log.stat().st_size if log.exists() else 0
   result=sp.call([sys.executable,'-u',str(W/'Scripts/queue.py'),shot,'--revision',str(version),'--count',str(need)])
   if not result:continue
   if not log.exists():sys.exit(result)
   text=log.read_bytes()[n:].decode(errors='replace')
   if 'STOP host floor reached ' not in text:sys.exit(result)
   # Only a low-memory stop with a confirmed resource record can be deferred.
   # The approved renderer always owns all model launches and preflights.
   with open(Q/'guard.log','a') as out:print(shot,'interrupted by host floor',text[-600:],file=out)
   if 'Verified ' in text:sp.run([sys.executable,str(W/'Scripts/partial.py'),shot,str(version)],check=True)
   else:sys.exit('interrupted before first take; inspect latest guard log')
   print('Only missing clips will be queued after resources return',flush=True)
   time.sleep(180)
if __name__=='__main__':
 with (Q/'production.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);run()
