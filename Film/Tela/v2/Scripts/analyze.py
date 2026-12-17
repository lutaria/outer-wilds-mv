from pathlib import Path
from collections import Counter
import json,sys,subprocess,numpy as np,csv
ROOT=Path(__file__).resolve().parents[1]; proj=ROOT.parents[2];sys.path.insert(0,str(ROOT/'Scripts/deps'))
from mido import MidiFile
def decode(file,sr=24000):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',str(file),'-ac','2','-ar',str(sr),'-f','f32le','-']),np.float32).reshape(-1,2)
def read(name):
 f=proj/'Music/MikoWorks/midi'/(name+'.mid')
 mid=MidiFile(f); timelines=[];tempos=[]
 for k,t in enumerate(mid.tracks):
  tick=0
  for m in t:
   tick+=m.time
   if m.type=='set_tempo':tempos.append((tick,m.tempo))
   if m.type=='time_signature':print('time',tick,m.numerator,m.denominator)
   if m.type=='note_on' and m.velocity>0:timelines.append((tick,k,m.note,m.velocity))
 tempos.sort()
 def tosec(t):
  s=0;l=0;b=500000
  for a,v in tempos:
   if t<a:break
   s+=(a-l)*b;l=a;b=v
  return round((s+(t-l)*b)/1e6/mid.ticks_per_beat,5)
 print(name,mid.length,mid.ticks_per_beat,'tempo',len(tempos),[(tosec(t),round(6e7/v,2)) for t,v in tempos][:35])
 nt=[(tosec(t),k,n,v,t/mid.ticks_per_beat) for t,k,n,v in sorted(timelines)]
 for k,t in enumerate(mid.tracks):
  a=[i for i in nt if i[1]==k]
  if not a:continue
  print('track',k,t.name,len(a),a[0][0],a[-1][0],min(i[2] for i in a),max(i[2] for i in a),'notes',[(round(i[0],2),i[2]) for i in a[:14]])
 return nt
if __name__=='__main__':
 for name in ['13. Echoes of the Eye',"15. Travelers' Encore",'6. 14.3 billion years']:
  num=name.split('.')[0]; notes=read(name)
  p=proj/'Music/MikoWorks/mp3'/(name.replace('billion years','Billion Years')+'.mp3')
  a=decode(p);sr=24000
  def db(x):return 20*np.log10(max(1e-9,float(x)))
  rms=[db(np.mean(a[i:i+2400]**2)**.5) for i in range(0,len(a),2400)]
  print('audio',len(a)/sr,'peak',db(abs(a).max()),'start & end > -50dB',next(i for i,r in enumerate(rms) if r>-50)*.1,max(i for i,r in enumerate(rms) if r>-50)*.1,'5s dB')
  print(' '.join(str(round(db(np.mean(a[i:i+sr*5]**2)**.5))) for i in range(0,len(a),sr*5)))
  with open(ROOT/f'QA/notes{num}.csv','w') as o: csv.writer(o).writerows([('sec','track','pitch','velocity','quarter')]+notes)
  with open(ROOT/f'QA/envelope{num}.csv','w') as o: csv.writer(o).writerows([('sec','rms dB')]+[(i/10,round(r,2)) for i,r in enumerate(rms)])
