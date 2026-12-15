"""Timeline of performances, source edits and measured sound for picture checks."""
import sys,csv,json,ast
sys.path.insert(0,'Scripts/lib')
import numpy as np,soundfile as sf
from cut import tc,shots,F
from ensemble import performance
from pathlib import Path
notes=performance()
assert json.loads(json.dumps(notes))==json.load(open('Animation/ensemble.json'))
with open('Audio/Performances.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['角色','音色','时间码','全片帧最近','起始秒','持续秒不含释音','MIDI音高','力度系数'])
 lines=[]
 for (role,events),inst in zip(notes.items(),['班卓琴','鼓','长笛','口琴','口哨','石键','弓弦']):
  a,sr=sf.read(f'Audio/{role}_221s.wav',dtype='float32');assert sr==48000 and len(a)==50*sr
  t=events[0][0]
  sample=float(np.flatnonzero(np.max(abs(a),axis=1)>1e-4)[0]/48000)
  print(role,'first',221+t,'audible',221+sample,'diff',round((sample-t)*1000,2),'ms')
  assert abs(sample-t)<.045
  for at,d,n,v in events:
   sec=221+at;frame=round(sec*30)
   lines.append([role,inst,tc(frame),frame+1,round(sec,5),round(d,6),n,round(v,5)])
 w.writerows(sorted(lines,key=lambda line:line[4]))
src=ast.parse(Path('Scripts/score.py').read_text())
cues=next(ast.literal_eval(n.value)for n in src.body if isinstance(n,ast.Assign)and n.targets[0].id=='cues')
with open('Audio/CueSamples.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['Track','Source IN','Source OUT','At sec','End sec','Timeline sample IN','OUT exclusive at 48k','Gain','Fade IN','Fade OUT'])
 for i,st,at,d,g,r1,r2 in cues:
  w.writerow([i,st,round(st+d,4),at,round(at+d,4),round(at*48000),round((at+d)*48000),g,r1,r2])
files=[Path('Audio/Answer.wav')]+[next(Path('Audio').glob('0%d_*.wav'%i))for i in range(1,6)]
assert all(sf.info(f).samplerate==48000 and sf.info(f).frames==1600*F and sf.info(f).channels==2 for f in files)
def rms(x):return round(float(10*np.log10(1e-14+np.mean(np.square(x,dtype='f8')))),3)
with open('QA/SoundByShot.csv','w',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['Shot','Scene','IN','OUT',*[p.stem+' RMS dBFS' for p in files]])
 for n,m in shots.items():
  levels=[rms(sf.read(p,start=(m['start']-1)*1600,frames=m['n']*1600,dtype='float32')[0])for p in files]
  w.writerow([m['id'],n,tc(m['start']-1),tc(m['end']),*levels])
print(len(lines),'notes',len(cues),'cues','full stems',len(files)-1)
