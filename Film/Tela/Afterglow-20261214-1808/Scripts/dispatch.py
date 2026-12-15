"""Serial dispatch via unmodified tela-video safety service. Never adjust the host."""
from batch import *
import base64, csv, re
TELA=Path('/mnt/e/H3-Local/Tela-WSL')
def host():
 source="$jobTag='afterglow-readonly'; $duration=3\n"+(TELA/'bench/host-metrics.ps1').read_text()
 p=sp.run(['/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe','-NoLogo','-NoProfile','-NonInteractive','-EncodedCommand',base64.b64encode(source.encode('utf-16le')).decode('ascii')],cwd=TELA,capture_output=True,timeout=30,text=True,check=True)
 rows=p.stdout.strip().splitlines()
 if len(rows)<2 or 'BLENDER' in rows or any(sp.run(['pgrep','-x',x],stdout=sp.DEVNULL).returncode==0 for x in ('blender','tela')):return False,rows[-1:] or ['No metrics']
 m=[min(float(r.split(',')[i]) for r in rows) for i in range(1,4)]
 return all(x>=v for x,v in zip(m,[8,9.5,2])),m
def run(args):
 for arg in args:
  tag=arg.split(':')[0]
  interruptions=0
  while True:
   ready,vals=host()
   with open(W/'QA/Logs/host-wait.csv','a') as fp:csv.writer(fp).writerow([dt.datetime.now().astimezone().isoformat(timespec='seconds'),tag,ready,*vals])
   if ready:
    try:batch(*arg.split(':'));break
    except SystemExit:
     reason=(W/'QA/Logs'/f'{tag}.log').read_text().split('["python3",')[-1]
     if any(t in reason for t in ('headroom too low to start','Blender is active','Another Tela process','another render or benchmark')):pass
     elif ('STOP host floor reached' in reason or 'Blender started' in reason or 'STOP lost host heartbeat' in reason) and interruptions<2:
      job=re.search(r'WSL job (tv-[0-9a-z_]+)\.',reason)[1]
      h=(TELA/'logs'/(job+'.host.csv')).read_text().splitlines()
      assert len(h)>1
      paths=list(W.glob('Runs/*/run.json'))
      records=[q for q in paths if job in q.read_text()]
      done=[]
      if records:
       p,=records
       data=json.loads(p.read_text())
       done=[c['seed'] for c in data['clips']]
       assert all((p.parent/c['file']).exists() and c['streams']['video']['nb_read_frames']=='120' for c in data['clips'])
       lines=(p.parent/'tela.log').read_text(errors='replace').splitlines() if (p.parent/'tela.log').exists() else []
      else:lines=[]
      with open(W/'QA/Logs/guards.jsonl','a') as fp:fp.write(json.dumps(dict(job=job,reason=reason[-520:],host=h[-2:],tela=lines[-3:],kept=done))+'\n')
      interruptions+=1
      if done:
       group,refs,tasks,seed=arg.split(':')
       assert done==list(range(int(seed),int(seed)+len(done)))
       remaining=tasks.split(',')[len(done):]
       if not remaining:break
       tag=group+'r'
       arg=':'.join([tag,refs,','.join(remaining),str(int(seed)+len(done))])
      print('Service released by guard. Kept',done,'; waiting for host recovery.',flush=True)
      time.sleep(160)
     else:raise
   time.sleep(55)
if __name__=='__main__':
 mutex=open(W/'QA/Logs/batch.lock','a')
 fcntl.flock(mutex,fcntl.LOCK_EX|fcntl.LOCK_NB)
 run(sys.argv[1:])
