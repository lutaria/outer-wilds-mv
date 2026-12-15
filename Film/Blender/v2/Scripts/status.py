import os,sys,json,time,datetime
from pathlib import Path
from cut import shots,F
def show():
 t=datetime.datetime.now().astimezone();print(t.isoformat(timespec='seconds'))
 for mode in ('raw','grade'):
  p=Path(f'Renders/{mode}');done=[];frames=bt=0;pending=[]
  for n,m in shots.items():
   ff=list((p/n).glob('*.jpg'));ct=len(ff)
   if ct==m['n']:done.append(n)
   elif ct:pending.append([n,ct,m['n']])
   frames+=ct;bt+=sum(q.stat().st_size for q in ff)
  print(mode,len(done),'shots',frames,'frames',pending,round(bt/1e9,3),'GB',round(bt/max(1,frames)/1024),'KiB/frame')
  if frames and mode=='raw':
   dt=(t-datetime.datetime.fromisoformat(Path('QA/begin_raw.txt').read_text().strip())).total_seconds()
   print('elapsed',round(dt,1),'speed',round(frames/max(1,dt),3),'fps','projected remaining',round((F-frames)*dt/frames/60,2),'min')
if __name__=='__main__':show()
