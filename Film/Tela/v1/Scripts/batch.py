from pathlib import Path
import sys,subprocess as sp,datetime as dt,os,json,shutil,fcntl,time
W=Path(__file__).resolve().parents[1]
R=W.parents[2]
TOOL=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))/'skills/tela-video/scripts/render.py'
refs={'P':'Reference/Tela/Prisoner.png','H':'Reference/Tela/Hatchling.png','A':'Reference/Tela/HatchlingSuit.png','S':'Reference/Tela/Solanum.png','X':'Preview/sky.jpg','T':'Reference/Shot-References/Nomai-Statue.jpg'}
def ref(r):return R/refs[r] if r in refs else W/'Refs'/r
def batch(tag,key,shots,seed,count=1):
 cmd=['python3',str(TOOL)]
 for name in key.split(','):cmd+=['--ref',str(ref(name))]
 for s in shots.split(','):cmd+=['--prompt-file',str(W/'Prompts'/f'{s}.txt')]
 cmd+=['--seed',str(seed),'--count',str(count),'--out',str(W/'Runs')]
 log=W/'QA/Logs'/f'{tag}.log'
 def now():return dt.datetime.now().astimezone().isoformat(timespec='seconds')
 print(now(),tag,shots,flush=True)
 with log.open('a',encoding='utf8') as f:
  f.write(now()+' '+json.dumps(cmd)+'\n');f.flush()
  with (W/'QA/Logs'/f'{tag}.dry.json').open('w') as dry:sp.run(cmd+['--dry-run'],cwd=R,stdout=dry,stderr=f,check=True)
  proc=sp.Popen(cmd,cwd=R,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,bufsize=1)
  for line in proc.stdout:
   f.write(now()+' '+line);f.flush();print(line.rstrip(),flush=True)
  if proc.wait():raise SystemExit(proc.returncode)
if __name__=='__main__':
 mutex=open(W/'QA/Logs/batch.lock','a')
 fcntl.flock(mutex,fcntl.LOCK_EX|fcntl.LOCK_NB)
 for arg in sys.argv[1:]:batch(*arg.split(':'))
