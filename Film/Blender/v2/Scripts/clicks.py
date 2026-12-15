"""Locate possible sharp isolated sample discontinuities. Intentionally not a listening verdict."""
from pathlib import Path
import numpy as np,subprocess,json,sys
files={'test':'Temp/remix/Answer.wav','main':'Output/out-wilds-mv-v2.mp4','alt':'Output/out-wilds-mv-v2.webm','master':'Audio/Answer.wav','music':'Output/out-wilds-mv-v2.mp3'}
def scan(name):
 p=files[name]
 x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-vn','-map','0:a:0','-ar','48000','-ac','2','-f','f32le','pipe:1']),np.float32).reshape(-1,2)
 assert len(x)>=48000*278
 out={'source':p,'frames_examined':len(x),'channels':[]}
 for k in [0,1]:
  a=x[:,k];d=np.abs(np.diff(a,prepend=np.float32(0.)))
  n=len(a)//480;blocks=d[:n*480].reshape(n,480)
  rms=np.sqrt(np.mean(blocks**2,axis=1))
  peak=blocks.max(1);t=int(d.argmax())
  flag=np.flatnonzero((peak>.08)&(peak>(rms+.00001)*11))
  sec=np.flatnonzero(peak>=.08)[:12]
  loud=np.flatnonzero((np.abs(a[:n*480].reshape(n,480))>=.0001).any(axis=1))
  silence=[(round((i+1)*.01,2),round(j*.01,2))for i,j in zip(loud[:-1],loud[1:])if j-i>40]
  q={'channel':k,'max_adjacent_step_fullscale':round(float(d[t]),6),'at':round(t/48000,6),'isolated_over_0.08_and_11x_rms_within_10ms':(flag*.01).round(4).tolist(),'quiet_below_80db_for_over_0.4s':silence,'end_step':float(d[-1]),'max_10ms_before_end':float(abs(a[-480:]).max())}
  out['channels'].append(q)
 print(name,str(out)[:640])
 json.dump(out,open('QA/'+name+'_clicks.json','w'),indent=2)
for name in sys.argv[1:]:scan(name)
