from pathlib import Path
import numpy as np,subprocess,json,sys
sys.path.insert(0,'Scripts/lib')
import mido
for i in [13,15,6]:
 a=Path('../../../Music/MikoWorks')
 f=next((a/'mp3').glob(str(i)+'. *mp3'))
 m=mido.MidiFile(next((a/'midi').glob(str(i)+'. *mid')))
 ar=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(f),'-ar','12000','-ac','1','-f','f32le','-']),np.float32)
 print(i,len(ar)/12000, m.length,m.ticks_per_beat,[(j,t.name,len(t))for j,t in enumerate(m.tracks)])
 t=0;notes=[];bpm=[];on={}
 for msg in m:
  t+=msg.time
  if msg.type=='set_tempo':bpm.append((round(t,2),round(mido.tempo2bpm(msg.tempo),1)))
  if msg.type in ['note_on','note_off']:
   k=msg.channel,msg.note
   if k in on:
    st,v=on.pop(k)
    notes.append([round(st,5),round(t-st,5),*k,v])
   if msg.type=='note_on' and msg.velocity:on[k]=(t,msg.velocity)
 notes.sort()
 json.dump(notes,open(f'Audio/{i}_notes.json','w'))
 print('BPM',bpm[:8],bpm[-4:])
 print('Ch',[(k,*np.round([min(a),max(a)],2),len(a))for k in sorted(set(q[2]for q in notes)) if (a:=[n[0]for n in notes if n[2]==k])])
 for x in range(0,len(ar)//12000+1,10):
  seg=[ar[j*12000:(j+1)*12000] for j in range(x,x+10)]
  print('%3d'%x,' '.join('%2d'%(-10*np.log10(1e-10+np.mean(y**2))) for y in seg if len(y)), ' '.join(str(n[3])for n in notes if x<=n[0]<x+3 and n[3]>56)[:60])
