from pathlib import Path
import sys,subprocess as sp,numpy as np,json,io
from analyze import ROOT as W
import soundfile as sf
def measure(src):
 p=W/src;q=W/'QA'/(p.name if p.suffix=='.mp3' else p.stem)
 a,r=sf.read(p,dtype='float32',always_2d=True) if p.suffix=='.wav' else (np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2),48000)
 a=a.astype('f')
 def db(x):return np.round(20*np.log10(np.maximum(1e-9,x)),3)
 n=r//100; v=db(np.sqrt((a[:len(a)//n*n].reshape(-1,n,2)**2).mean((1,2))))
 s=np.nonzero(np.diff(np.r_[0,v<-60,0]))[0].reshape(-1,2)
 b=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',str(p),'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE).stderr.decode(errors='replace').split('Summary:')[-1]
 out=dict(source=src,samples=len(a),duration=len(a)/r,rate=r,rms=db(np.mean(a*a,axis=0)**.5).tolist(),peak=db(abs(a).max(0)).tolist(),clip=int((abs(a)>=1).sum()),quiet_60=[(i/100,j/100) for i,j in s if j-i>100],ends=[float(np.max(v[:100])),float(np.max(v[-100:]))],r128=b)
 print(out)
 np.savetxt(str(q)+'-10ms.csv',np.stack([np.arange(len(v))/100,v],1),delimiter=',',fmt='%.3f')
 Path(str(q)+'.audio.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 for t in [31.81,40.48,43.37,83.85,86.74,130.12,150.36,160.48,173.49,179.52,220,242.45,264.875,274,279.5]:
  i=round(100*t);print(t,[float(np.round(x.mean(),1)) for x in [v[i-50:i-5],v[i-5:i+5],v[i+5:i+50]]])
if __name__=='__main__':
 for src in sys.argv[1:]:measure(src)
