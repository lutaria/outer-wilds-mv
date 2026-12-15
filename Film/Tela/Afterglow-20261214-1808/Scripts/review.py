"""Review a series of complete, verified candidates on a local player at 1x."""
from timeline import *
import subprocess as sp,re,time
def find_clip(seed):
 paths=list(W.glob(f'Runs/*/*-s{seed}.mp4'))
 if not paths:
  logs=[l for l in (W/'QA/Logs').glob('*.log') if 'WSL job ' in l.read_text(errors='ignore')]
  tag=re.findall(r'WSL job (tv-[0-9a-z_]+)\.',max(logs,key=lambda p:p.stat().st_mtime).read_text())[-1]
  folder=Path('/mnt/e/H3-Local/Tela-WSL/tmp')/tag/'results'
  data=json.load(open(folder/'run.json'))
  paths=[folder/c['file'] for c in data['clips'] if c['seed']==int(seed)]
 assert len(paths)==1,seed
 return paths[0]
if __name__=='__main__':
 for s in sys.argv[1:]:
  clip=find_clip(int(s))
  tag='v'+s
  meta=W/'QA/Checks'/(tag+'-player.json')
  sp.run(['python3','Scripts/check_sources.py',str(clip)],check=True)
  if not meta.exists():
   with open(W/'QA/Logs/playback.txt','a') as fp:
    ret=sp.run(['python3','Scripts/playercheck.py',str(clip),tag],stdout=fp,stderr=fp)
  if not meta.is_file():print('REVIEW ERROR',s); continue
  m=json.load(open(meta))
  print(s,m['ended'],m['rate'],m['log'][-1][-2:],m['windows'][0]['peak_rms'],flush=True)
