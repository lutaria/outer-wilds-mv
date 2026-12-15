import sys,subprocess,os,json
from pathlib import Path
W=Path(__file__).resolve().parents[1]
os.chdir(W)
sys.path.insert(0,str(W/'Scripts/lib'))
import numpy as np, mido
R=W.parents[2]
M=R/'Music/MikoWorks'
names=['13. Echoes of the Eye',"15. Travelers' Encore","6. 14.3 Billion Years"]
def read(path,sr=48000):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(path),'-ar',str(sr),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
def parse(i):
 name=names[i]
 m=mido.MidiFile(M/'midi'/(name.replace('Billion Years','billion years')+'.mid'))
 tempi=[]; tick=0; t=0; dt=500000
 for msg in mido.merge_tracks(m.tracks):
  tick+=msg.time;t+=mido.tick2second(msg.time,m.ticks_per_beat,dt)
  if msg.type=='set_tempo':
   dt=msg.tempo;tempi.append((tick,t,dt))
 def ts(tick):
  a,b,p=next((x for x in tempi[::-1] if x[0]<=tick),(0,0,500000))
  return b+mido.tick2second(tick-a,m.ticks_per_beat,p)
 print(name,'length',round(t,2),'tpb',m.ticks_per_beat,'tempo',[(round(b,2),round(6e7/p,2)) for a,b,p in tempi[:15]],'changes',len(tempi))
 tracks=[]
 for j,tr in enumerate(m.tracks):
  tick=0;active={};ns=[]
  for msg in tr:
   tick+=msg.time
   if msg.type not in ['note_on','note_off']:continue
   if msg.type=='note_on' and msg.velocity:
    active[msg.note]=(ts(tick),msg.velocity)
   elif msg.note in active:
    s,v=active.pop(msg.note);ns.append((round(s,5),round(ts(tick),5),msg.note,v))
  ns.sort()
  if ns:print(j,tr.name,len(ns),ns[0],ns[-1],min(x[2] for x in ns),max(x[2] for x in ns))
  tracks.append(ns)
 y=read(M/'mp3'/(name+'.mp3'),12000).mean(axis=1)
 sec=np.pad(y,(0,12000-len(y)%12000)).reshape(-1,12000)
 rms=lambda a: 10*np.log10(1.e-12+np.mean(a**2,axis=-1))
 bars=' ▁▂▃▄▅▆▇█'
 print('mp3',len(y)/12000,'max1s',np.argmax(rms(sec)),'start',np.where(abs(y)>.001)[0][0]/12000,'end',np.where(abs(y)>.001)[0][-1]/12000)
 for a in range(0,len(sec),60):print(a, ''.join(bars[int(x)] for x in np.clip(np.rint((rms(sec[a:a+60])+45)/4),0,8)))
 open('Edit/music'+str(i)+'.json','w').write(json.dumps(dict(title=name,tempi=tempi,notes=tracks,rms_db=rms(sec).round(2).tolist()),ensure_ascii=False))
if __name__=='__main__':
 for i in range(3):parse(i)
