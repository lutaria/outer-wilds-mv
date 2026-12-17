import os,subprocess as sp,time,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.environ.setdefault('PULSE_SERVER','unix:/mnt/wslg/PulseServer')
with open(root/'QA/playback.log','a',buffering=1) as log:
 for item in sys.argv[1:]:
  path,at,dur=item.split('|'); fn=Path(path)
  if not fn.is_absolute():fn=root/path
  t=time.monotonic()
  print(time.strftime('%F %T'),fn.name,at,dur,'WSLg Pulse, 1x, monitor gain -24 dB',file=log)
  p=sp.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-re','-ss',at,'-i',str(fn),'-t',dur,'-vn','-af','volume=-24dB','-f','pulse','Score reference'],stderr=log)
  print('exit',p.returncode,'wall',round(time.monotonic()-t,2),file=log)
