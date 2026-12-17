"""Resume approved rows only, from the first unverified source for each batch."""
from dispatch import *
from timeline import index
def pending(stop):
 known=index()
 with open(W/'Edit/Plan.txt') as fp:
  for line in fp:
   name,keys,tasks,seed=line.strip().split(':')
   if name==stop:break
   shots=tasks.split(',');base=int(seed)
   for i,s in enumerate(shots):
    if str(base+i) not in known:
     assert not any(str(base+k) in known for k in range(i,len(shots)))
     assert all(ref(x).is_file() for x in keys.split(','))
     yield ':'.join([name+('more' if i or (W/'QA/Logs'/f'{name}.log').exists() else ''),keys,','.join(shots[i:]),str(base+i)])
     break
    row=known[str(base+i)]
    assert row['prompt']==(W/'Prompts'/(s+'.txt')).read_text().strip() and (W/row['file']).is_file()
if __name__=='__main__':
 if '--wait' in sys.argv:
  prior=sys.argv[sys.argv.index('--wait')+1] if sys.argv.index('--wait')+1<len(sys.argv) else 'afterglow-stage1'
  while sp.run(['systemctl','--user','is-active','--quiet',prior+'.service']).returncode==0:time.sleep(15)
  log=(W/'QA/Logs'/(prior+'.txt')).read_text()
  if 'Output directory:' not in log.split('WSL job')[-1]:raise SystemExit('Unexpected prior exit. Inspect the previous log.')
  if 'STOP' in log.split('WSL job')[-1]:
   assert 'host floor reached' in log.split('WSL job')[-1] or 'Blender' in log.split('WSL job')[-1]
   print('Previous service stopped at guard floor, waiting on original safety checks.')
 mutex=open(W/'QA/Logs/batch.lock','a')
 if '--plan' not in sys.argv:fcntl.flock(mutex,fcntl.LOCK_EX|fcntl.LOCK_NB)
 todo=list(pending(sys.argv[1]))
 print('Remaining',todo,flush=True)
 if '--plan' not in sys.argv:run(todo)
