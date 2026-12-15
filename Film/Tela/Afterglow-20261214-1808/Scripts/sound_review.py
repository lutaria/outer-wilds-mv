"""Audit bus construction, character entrances and the complete master loudness envelope."""
from timeline import *
import re,subprocess as sp
import numpy as np
def outline():
 data=[]
 for key,actor,action in [('Chert','切特','手鼓'),('Riebeck','瑞拜克','班卓'),('Gabbro','加布罗','长笛'),('Feldspar','费尔德斯巴','口琴'),('Esker','埃斯科','口哨'),('Solanum','所莱内姆','石琴'),('Prisoner','幽禁者','弓弦')]:
  x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-ss','140','-i','Audio/'+key+'.wav','-f','f32le','-ar','48000','-ac','2','-']),'<f4').reshape(-1,2)
  t=np.flatnonzero(np.abs(x).max(axis=1)>.0005)
  data.append(dict(track=key+'.wav',actor=actor,voice=action,first_s=round(t[0]/48000+140,5),last_s=round(t[-1]/48000+140,5),max_dBFS=round(float(20*np.log10(abs(x).max())),2)))
 assert all(a['first_s']<b['first_s'] for a,b in zip(data,data[1:]))
 savecsv('Audio/Ensemble.csv',data)
 log=Path('QA/Logs/master-levels.txt')
 if log.exists():
  q=[(float(a),float(b),float(c)) for a,b,c in re.findall(r't:\s*([0-9.]+).*?M:\s*([-0-9.]+) S:\s*([-0-9.]+)',log.read_text())]
  rows=[]
  times=[0,10.6,15.7,20.4,26.04,29.1,35.05,38.5,44.23,50.2,62.6,66.7,68.1,73.8,80.1,91.6,98,104.5,108.6,113.5,117.9,129.7,136.8,140.6,155.3,160,163,165,169,170.01]
  for a,b in zip(times,times[1:]):
   block=[(y,x,z) for x,y,z in q if a<=x<b]
   rows.append(dict(in_s=a,out_s=min(b,170),min_400ms_LUFS=min(block)[0],max_400ms_LUFS=max(block)[0],max_at_s=max(block)[1]))
  savecsv('QA/Checks/Music-dynamics.csv',rows)
  print('peak',max(rows,key=lambda e:e['max_400ms_LUFS']),'end',rows[-1])
if __name__=='__main__':outline()
