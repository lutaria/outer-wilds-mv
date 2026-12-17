"""Invoke the installed guard once for each selected interval, never bypass guard or join audio."""
from prep import *
import subprocess as sp,os,datetime,time,fcntl,argparse,re
def render(shot,revision,count,refs=None):
 rec=next(c for c in rows(E/'Cuts.csv') if c['shot']==shot)
 guard=Path(os.environ.get('CODEX_HOME',str(Path.home()/'.codex')))/'skills/tela-video/scripts/render.py'
 seed=93180540+1000*int(shot[1:])+revision*10
 runname=shot+'-v%02d'%revision
 ledger=Q/'Batches';ledger.mkdir(exist_ok=True);record=ledger/(runname+'.json')
 if record.exists():
  print(runname,'already has a record, checking')
  item=json.loads(record.read_text())
  assert (W/item['run']).is_file()
  return
 key1=K/(rec['k1']+'.png') if refs is None else Path(refs)
 key2=K/(rec['k2']+'.png')
 command=['python3',str(guard),'--ref',str(key1),'--ref',str(key2),'--prompt-file',str(W/rec['prompt']),'--out',str(W/'Runs'),'--count',str(count),'--seed',str(seed)]
 if sp.run(['pgrep','-x','blender'],stdout=sp.DEVNULL).returncode==0:raise RuntimeError('Blender active, defer this batch')
 before=datetime.datetime.now().astimezone().isoformat()
 dry=sp.run(command+['--dry-run'],cwd=W.parents[2],capture_output=True,text=True)
 (ledger/(runname+'.dry.txt')).write_text(dry.stdout+dry.stderr)
 if dry.returncode:sys.exit(dry.stderr)
 log=ledger/(runname+'.txt')
 print('START',runname,before,flush=True)
 with log.open('a',buffering=1) as f:
  print(before,json.dumps(command,ensure_ascii=False),file=f)
  proc=sp.Popen(command,cwd=W.parents[2],stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
  for line in proc.stdout:
   print(line,end='',flush=True);f.write(line)
  status=proc.wait()
 if status:sys.exit('stopped by renderer, inspect '+str(log))
 folder=Path(re.findall('Output directory: (.+)',log.read_text())[-1]).resolve()
 manifest=folder/'run.json';m=json.loads(manifest.read_text())
 assert len(m['clips'])==count and not m['join'] and m['backend']=='wsl-linux'
 assert [str(Path(i).resolve()) for i in m['inputs']]==[str(key1.resolve()),str(key2.resolve())]
 for idx,clip in enumerate(m['clips']):
  assert clip['seed']==seed+idx and (folder/clip['file']).is_file() and (folder/clip['sheet']).is_file()
 item=dict(shot=shot,revision=revision,command=command,start=before,finish=datetime.datetime.now().astimezone().isoformat(),run=str(manifest.relative_to(W)),seeds=[j['seed'] for j in m['clips']],start_s=m.get('startup_s'),request_s=[j['request_s'] for j in m['clips']],trim_s=[j['trim_s'] for j in m['clips']],total_s=m.get('total_s'))
 record.write_text(json.dumps(item,indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('shots',nargs='+');ap.add_argument('--revision',default=1,type=int);ap.add_argument('--ref-start');ap.add_argument('--count',default=2,type=int);args=ap.parse_args()
 if args.ref_start:assert len(args.shots)==1
 with (Q/'render.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_NB|fcntl.LOCK_EX)
  assert len(rows(Q/'keycheck.csv'))==156
  for shot in args.shots:render(shot,args.revision,args.count,args.ref_start)
