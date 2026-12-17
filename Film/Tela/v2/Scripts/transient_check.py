"""Locate isolated audio steps and measure attack levels at picture and music edits."""
from prep import *
from analyze import decode
import numpy as np
def check(p):
 a=decode(W/p,48000)
 assert len(a)>=13440000
 a=a[:13440000]
 delta=np.max(np.abs(np.diff(a,axis=0,prepend=np.zeros((1,2),dtype='f'))),axis=1)
 blocks=delta.reshape(-1,960)
 pk=blocks.max(1)
 rms=np.sqrt((blocks**2).mean(1))
 flags=np.nonzero((pk>.02)&(pk>14*rms))[0]
 at=np.argmax(delta)
 print(p, 'start',a[0].tolist(),'last',a[-1].tolist(),'max delta',float(delta[at]),'at',at/48000,'outlier windows',list(flags/50)[:24],len(flags))
 sr=48000
 for name,seconds in [('picture',[int(x['in24'])/24 for x in rows(E/'Cuts.csv')][1:]),('music',sorted({float(c[k]) for c in cues for k in ('in_s','out_s') if 0<float(c[k])<280}))]:
  for s in seconds:
   i=round(s*sr)
   yield dict(file=p,edit=name,s=s,max_step_2ms=float(delta[i-48:i+48].max()),surrounding_peak_100ms=float(delta[i-2400:i+2400].max()),step=float(delta[i]))
if __name__=='__main__':
 write(Q/'Audio-joins.csv',[item for p in sys.argv[1:] for item in check(p)])
