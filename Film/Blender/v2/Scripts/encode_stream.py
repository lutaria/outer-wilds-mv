"""Encode complete shots in cut order as they leave the compositing queue."""
import os,sys,time,subprocess,json,hashlib
from pathlib import Path
import encode
from cut import shots,F
from queue_render import valid
os.nice(8)
def remux(cmd):
 Path("Temp").mkdir(exist_ok=True)
 a=cmd.index('-f');b=cmd.index('Renders/cut/%06d.jpg')
 cmd=cmd[:cmd.index('-framerate')]+['-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0']+cmd[b+1:]
 target=Path(cmd[-1]);tmp=Path('Temp')/('muxing_'+target.name);cmd[-1]=str(tmp)
 cmd[cmd.index('-threads')+1]='6'
 print(' '.join(cmd),flush=True)
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 digest=hashlib.sha256();count=0
 try:
  for n,m in shots.items():
   while not valid(n,'grade'):
    if p.poll() is not None:raise ValueError(p.returncode)
    time.sleep(2.0)
   time.sleep(.45)
   for j in range(1,m['n']+1):
    fp=Path(f'Renders/grade/{n}/{j:04}.jpg');buf=fp.read_bytes();assert buf[-2:]==b'\xff\xd9'
    p.stdin.write(buf);digest.update(buf);count+=1
   print('FED',m['id'],n,count,flush=True)
  assert count==F
 finally:p.stdin.close()
 assert p.wait()==0
 assert not target.exists()
 os.rename(tmp,target);print('DONE',target,digest.hexdigest(),flush=True)
encode.cmd=remux
encode.export(sys.argv[1])
