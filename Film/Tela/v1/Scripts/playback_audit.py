"""Cross-check output of the local digital sink against the 48 kHz master in several windows."""
import numpy as np
from scipy.signal import correlate
from delivery_check import levels,capture,Path,json,sys
def pcm(p):
 return np.frombuffer(capture(['ffmpeg','-v','error','-xerror','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),'f').reshape(-1,2)
def examine(tag):
 base=Path('QA/Checks')/tag
 m=json.loads(Path(str(base)+'-player.json').read_text())
 monitor=pcm(str(base)+'-monitor.flac')
 pts=m['log'];q=[r for r in pts if not r[4] and r[1]>0.12]
 out=dict(duration=m['duration'],last=m['currentTime'],clock=m['rate'],trusted=m['trusted'],ended=m['ended'],state=m['state'],volume=m['volume'],muted=m['muted'],device_length=round(len(monitor)/48000,4),player_frames=pts[-1][-2],player_drops=pts[-1][-1],active_intervals=len(q),device_levels=levels(monitor),player_meter=m['windows'])
 assert m['trusted'] and m['rate']==1 and m['state']=='running'
 assert all(r[2]==m['muted'] and r[3]==m['volume'] and r[5]==1 for r in q)
 if m['muted']:assert max(o['peak_dBFS'] for o in out['device_levels'])< -75
 elif m['ended'] and m['duration']>=169:
  y=pcm('Audio/Mix.wav')
  out['loopback']=[]
  for t in [1,27,43,84,111,155,166]:
   a=int(t*48000);b=a+48000
   ref=y[a:b].mean(axis=1).astype('d')
   start=max(0,a-48000)
   dest=monitor[start:b+6*48000].mean(axis=1).astype('d')
   cc=correlate(dest,ref,mode='valid',method='fft')
   e=np.cumsum(np.r_[0.,dest**2]);norm=np.sqrt(np.maximum(0,e[len(ref):]-e[:-len(ref)]))
   cc/=np.maximum(1e-8,norm*np.linalg.norm(ref))
   i=int(np.argmax(cc));x=monitor[start+i:start+i+len(ref)]
   out['loopback'].append(dict(pts=t,start_offset_samples=start+i-a,similarity=round(float(cc[i]),5),rms_dBFS=[o['rms_dBFS'] for o in levels(x)]))
  offsets=[v['start_offset_samples'] for v in out['loopback']]
  out['span_ms']=round((max(offsets)-min(offsets))/48,3)
  out['max_meter_step_s']=round(max(b[1]-a[1] for a,b in zip(q,q[1:])),3)
 Path(str(base)+'-device.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
 print(tag,{k:v for k,v in out.items() if k!='player_meter'})
if __name__=='__main__':
 for a in sys.argv[1:]:examine(a)
