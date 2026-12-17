"""Compare decoded output to editorial source, channel by channel, no system audio capture."""
from analyze import ROOT as W,decode
import numpy as np,json,sys
from scipy.signal import correlate,correlation_lags
def align(source):
 a=decode(W/'Audio/Mix.wav',48000);b=decode(W/source,48000)
 print('decoded',source,len(a),len(b))
 matches=[]
 for t in [0,20,43,80,134,159,194,205,241,260,274]:
  for i in range(2):
   k=t*48000;n=4*48000;x=a[k:k+n,i].astype('f');y=b[k:k+n,i].astype('f')
   cross=correlate(y,x,mode='full',method='fft');pos=int(cross.argmax())
   shift=pos-n+1;coef=float(cross[pos]/np.sqrt(np.dot(x,x)*np.dot(y,y)))
   matches.append(dict(s=t,ch=i,lag=shift,correlation=coef))
 print('maximum absolute sample error',max(abs(j['lag']) for j in matches),'minimum correlation',min(j['correlation'] for j in matches))
 label=(W/source).name if source.endswith('.mp3') else (W/source).stem
 (W/'QA'/(label+'-mixmatch.json')).write_text(json.dumps(matches,indent=2))
for s in sys.argv[1:]:align(s)
