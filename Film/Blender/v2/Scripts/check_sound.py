import sys,subprocess,re,json,csv,os
sys.path.insert(0,'Scripts/lib')
import soundfile as sf,numpy as np,scipy.signal as ss
from pathlib import Path
from cut import F
sr=48000
def measure(name):
 p={'pre':'QA/Previs.mp4','main':'Output/out-wilds-mv-v2.mp4','alt':'Output/out-wilds-mv-v2.webm','music':'Output/out-wilds-mv-v2.mp3','master':'Audio/Answer.wav'}[name]
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',p,'-vn','-map','0:a:0','-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2)
 assert np.all(np.isfinite(a))
 stat=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
 json.dump(stat,open(f'QA/{name}_probe.json','w'),indent=1,ensure_ascii=False)
 l=subprocess.run(['ffmpeg','-nostats','-i',p,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True).stderr
 Path(f'QA/{name}_loudness.txt').write_text(l)
 audio=next(x for x in stat['streams'] if x['codec_type']=='audio')
 report=dict(name=p,codec=audio['codec_name'],profile=audio.get('profile'),channels=audio['channels'],layout=audio.get('channel_layout'),rate=audio['sample_rate'],default=audio['disposition']['default'],samples=len(a),duration=len(a)/sr,offset=audio.get('start_time'),rms=np.sqrt(np.mean(np.square(a,dtype='f8'),axis=0)).tolist(),peak=np.abs(a).max(axis=0).tolist(),clipped=int((abs(a)>=1).sum()),LUFS=float(re.findall(r'I:\s+(-?\d+\.\d+) LUFS',l)[-1]),LRA=float(re.findall(r'LRA:\s+(-?\d+\.\d+) LU',l)[-1]),true_peak=float(re.findall(r'Peak:\s+(-?\d+\.\d+) dBFS',l)[-1]))
 def db(x):return np.round(10*np.log10(1e-15+np.mean(np.square(x,dtype='f8'),axis=0)),3).tolist()
 report['intro_500ms_dB']=db(a[:24000]);report['last_500ms_dB']=db(a[-24000:]);report['last_20ms_dB']=db(a[-960:])
 for i in [0,1]:
  ix=np.flatnonzero(np.abs(a[:,i])>.0001)
  report['start_end_above_-80dB_'+str(i)]=[round(float(ix[0]/sr),6),round(float(ix[-1]/sr),6)]
 report['sync_samples']={}
 for t in [1,38,56,96,122,143,171,203,228,256,270]:
  seg=slice(t*sr,(t+2)*sr);x=a[seg];ref,_=sf.read('Audio/Answer.wav',start=t*sr,frames=2*sr,dtype='float32')
  shift=[];cc=[]
  for j in [0,1]:
   lag=int(ss.correlate(x[:,j],ref[:,j],mode='full',method='fft').argmax()-len(x)+1)
   shift.append(lag);cc.append(round(float(np.corrcoef(x[:,j],ref[:,j])[0,1]),6))
  report['sync_samples'][t]={'lag':shift,'correlation':cc}
 with open(f'QA/{name}_seconds.csv','w')as f:
  w=csv.writer(f);w.writerow(['second','left dB','right dB','peak L','peak R'])
  for t in range(len(a)//sr):
   x=a[t*sr:(t+1)*sr];w.writerow([t,*db(x),*np.max(abs(x),axis=0)])
 print(name,str(report)[:750],flush=True)
 json.dump(report,open(f'QA/{name}_audio.json','w'),indent=1)
if __name__=='__main__':
 for arg in sys.argv[1:]:measure(arg)
