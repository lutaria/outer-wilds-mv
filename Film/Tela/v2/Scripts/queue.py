"""Serial queue. Read-only scheduling before render.py, which retains all original safety checks."""
from prep import *
from pathlib import Path
from datetime import datetime
import os,time,subprocess as sp,shutil,sys,fcntl,argparse
ps='/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe'
script="""$ErrorActionPreference='Stop';[Threading.Thread]::CurrentThread.CurrentCulture=[Globalization.CultureInfo]::InvariantCulture
$a=[Diagnostics.PerformanceCounter]::new("Memory","Available Bytes")
$c=[Diagnostics.PerformanceCounter]::new("Memory","Committed Bytes")
$m=[Diagnostics.PerformanceCounter]::new("Memory","Commit Limit")
@([math]::round($a.RawValue/1GB,4),[math]::round(($m.RawValue-$c.RawValue)/1GB,4),[math]::round(([IO.DriveInfo]::new("C:\\")).AvailableFreeSpace/1GB,4),[Diagnostics.Process]::GetProcessesByName("blender").Count)"""
def stamp():return datetime.now().astimezone().isoformat(timespec='seconds')
def free():
 a,c,d,b=map(float,sp.check_output([ps,'-NoProfile','-NonInteractive','-Command',script],text=True,timeout=25).strip().split())
 b+=int(not sp.call(['pgrep','-x','blender'],stdout=sp.DEVNULL))
 t=int(not sp.call(['pgrep','-x','tela'],stdout=sp.DEVNULL))
 e=round(shutil.disk_usage('/mnt/e/H3-Local/Tela-WSL').free/2**30,2)
 return min(a-8,c-9.5,d-2,e-32)>=0 and b==0 and t==0,dict(ram=a,commit=c,volume=d,blender=b,tela=t,e_free=e)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('shots',nargs='+');ap.add_argument('--revision',type=int,default=1);ap.add_argument('--ref-start');ap.add_argument('--count',type=int,default=2);args=ap.parse_args()
 # A correction uses exactly the same serial worker, lock, dry-run and checks.
 planfile=E/'Corrections.json'
 if planfile.is_file() and args.revision==1:
  for row in json.loads(planfile.read_text()):
   label=row["shot"]+"-v%02d"%row["revision"]
   if (Q/"Batches"/(label+".json")).exists():continue
   if (Q/"Batches"/(label+".txt")).exists():
    print(label,"previously interrupted, awaiting review",flush=True);continue
   submit(argparse.Namespace(shots=[row["shot"]],revision=row["revision"],count=row.get("count",2),ref_start=row.get("ref_start")))
 submit(args)
def submit(args):
 for shot in args.shots:
  if (Q/'Batches'/(shot+'-v%02d.json'%args.revision)).exists():continue
  while True:
   ok,vals=free()
   with open(Q/'guard.log','a') as f:print(stamp(),shot,'ready' if ok else 'defer',json.dumps(vals),file=f)
   if ok:break
   print(stamp(),shot,'Waiting for headroom',vals,flush=True)
   time.sleep(60)
  cmd=[sys.executable,'-u',str(W/'Scripts/batch.py'),shot,'--revision',str(args.revision),'--count',str(args.count)]
  if args.ref_start:assert len(args.shots)==1;cmd+=['--ref-start',args.ref_start]
  # A rejected preflight performed no work. If availability changed during
  # the launch, defer the same batch and require full checks again. Never
  # automatically restart a killed worker, a partial take or a monitor error.
  logfile=Q/'Batches'/(shot+'-v%02d.txt'%args.revision)
  while True:
   mark=logfile.stat().st_size if logfile.exists() else 0
   ret=sp.call(cmd)
   if not ret:break
   if not logfile.exists():sys.exit(ret)
   with logfile.open('rb') as src:
    src.seek(mark);attempt=src.read().decode(errors='replace')
   if 'Launched ' in attempt or 'Rendering ' in attempt or 'STOP headroom too low to start' not in attempt:sys.exit(ret)
   with open(Q/'guard.log','a') as f: print(stamp(),shot,'no worker launched: waiting after failed preflight',attempt[-320:],file=f)
   while True:
    time.sleep(90)
    ok,vals=free()
    with open(Q/'guard.log','a') as f: print(stamp(),shot,'recheck',json.dumps(vals),file=f)
    if ok:break
  print(stamp(),shot,'verified batch complete',flush=True)
if __name__=='__main__':
 with open(Q/'serial.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);main()
