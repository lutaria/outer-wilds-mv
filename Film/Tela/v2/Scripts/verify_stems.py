"""Compare the editable stems against the entire 24-bit music and final mix."""
from analyze import ROOT as W
import json,soundfile as sf,numpy as np
from contextlib import ExitStack
A=W/'Audio'
routing=json.loads((A/'Routing.json').read_text())
score_gain=float((A/'score-gain.txt').read_text())
gain=routing['output_gain']
assert routing['tracks']==['Score','Ambience','Foley']
rate=routing['rate']
n=rate*routing['duration']
fade=round(rate*.28)
errors=[]
with ExitStack() as stack:
 files={key:stack.enter_context(sf.SoundFile(A/(key+'.wav'))) for key in ['Cover','Voices','Score','Ambience','Foley','Mix']}
 assert all((f.frames,f.samplerate,f.channels,f.subtype)==(n,rate,2,'PCM_24') for f in files.values())
 for s in range(routing['duration']):
  buf={k:f.read(rate,dtype='float32') for k,f in files.items()}
  x=(buf['Cover']+buf['Voices'])*score_gain
  y=(buf['Score']+buf['Ambience']+buf['Foley'])*gain
  if s==routing['duration']-1:y[-fade:]*=np.linspace(1,0,fade)[:,None]
  errors.append([s,float(np.max(np.abs(x-buf['Score']))),float(np.max(np.abs(y-buf['Mix'])))])
p=abs(np.array(errors)[:,1:]).max(axis=0)
np.savetxt(W/'QA/stem-test.csv',errors,header='second,score_max_abs_error,mix_max_abs_error',fmt=['%d','%.12f','%.12f'],delimiter=',')
print('stems and renders',n,'samples per channel verified. Max difference in 24 bit LSBs, Score and Mix',p*2**23)
assert max(p)*2**23<=6
