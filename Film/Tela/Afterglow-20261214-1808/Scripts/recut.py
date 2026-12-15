"""Reload and reconform an inclusive range. Compare raw frames and audio against final MP4."""
from timeline import *
import subprocess as sp
import numpy as np
from scipy.signal import correlate
def run():
 build()
 rows=readcsv('Edit/Cuts.csv');ids=[e['id'] for e in rows]
 sel=rows[ids.index('R4'):ids.index('R7')+1];offset=int(sel[0]['first'])-1;n=int(sel[-1]['last'])-offset
 out=Path('QA/Checks/Recut.mp4')
 sp.run(['python3','Scripts/picture.py','--range','R4','R7','--output',str(out)],check=True)
 def get(path):return json.loads(Path(path).read_text())['clips']
 main={q['id']:q for q in get('QA/Logs/After-the-Signal-edit.json')}
 clips=get('QA/Logs/Recut-edit.json')
 assert len(clips)==len(sel)
 for c in clips:
  orig=main[c['id']]
  for key in ['source','frames','hash_bgr']:assert c[key]==orig[key]
 def read(p,a):
  raw=sp.check_output(['ffmpeg','-hide_banner','-v','error','-ss',str(a/30),'-i',str(p),'-t',str(n/30),'-ac','2','-ar','48000','-f','f32le','-'])
  d=np.frombuffer(raw,'<f4').reshape(-1,2);assert len(d)==n*1600
  return d
 x=read('Output/After-the-Signal.mp4',offset);y=read(out,0);z=read('Audio/Mix.wav',offset)
 def corr(x,y):return [round(float(np.corrcoef(a,b)[0,1]),7) for a,b in zip(x.T,y.T)]
 stats=dict(first=offset+1,last=offset+n,frame_count=n,clips=[c['id'] for c in clips],all_hashes_identical=True,decoded_audio_samples=len(x),master_vs_recut=corr(x,y),mix_vs_recut=corr(z,y))
 assert min(stats['mix_vs_recut']+stats['master_vs_recut'])>.99
 Path('QA/Checks/recut-compare.json').write_text(json.dumps(stats,indent=2));print(stats)
if __name__=='__main__':run()
