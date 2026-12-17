"""Continuous sound stage, no rendered video sound. Event offsets relative to the locked musical bar map."""
from score import *
from prep import plan,rows
from scipy.signal import fftconvolve,sosfilt
import json
rng=np.random.default_rng(9318054)
tracklog=[]
def env(d,a=.03,r=.3):
 t=np.arange(sm(d),dtype='f')/sr
 return np.sin(np.pi*.5*np.clip(np.minimum(t/a,(d-t)/r),0,1))**2
def noise(d,lo,hi):
 x=sosfilt(butter(2,[lo,hi],'bandpass',fs=sr,output='sos'),rng.standard_normal(sm(d)).astype('f')).astype('f')
 return x/(np.std(x)+1e-7)
def atom(y,t,d,g,hz,end,pan=0,a=.018,r=.4,s=0):
 u=np.arange(sm(d),dtype='f')/sr;phi=hz*u+(end-hz)*u*u/(2*d)
 x=(np.sin(2*np.pi*phi)+.17*np.sin(4*np.pi*phi))*env(d,a,r)*np.exp(-u*s)
 add(y,x,t,db(g),pan)
def air(y,t,d,lo,hi,g,pan=0,a=.12,r=.6):
 add(y,env(d,a,r)*noise(d,lo,hi),t,db(g),pan)
def location(y,t,d,lo,hi,g):
 for pan in [-.68,.68]:
  air(y,t,d,lo,hi,g,pan,min(1.75,d*.35),min(2.7,d*.4))
def room(y):
 fire=decode(proj/'Sound/fire.wav',sr)
 for t,d,g,start in [(18.5,6.8,-34,1),(39.9,4,-39,5),(105,8,-40,2),(129,6,-35,6),(141,6,-42,2),(174,5,-41,0),(219,11.5,-31,0),(229,11.5,-33,1),(239,12,-34,0),(249,11,-36,1),(257,8.5,-40,4)]:
  x=fire[sm(start):sm(start+d)];x=x*env(len(x)/sr,min(1,d*.22),min(2,d*.27))[:,None]
  add(y,x,t,db(g)/max(.0001,np.sqrt(np.mean(x*x))))
 for a,b,l,h,g in [(0,13,180,1600,-49),(7,23,51,240,-44),(18,33,220,1200,-51),(24,43.7,58,160,-47),(43,56,42,278,-44),(51,62,185,630,-46),(59,69,160,900,-49),(66,76.6,46,410,-48),(76,83,540,2890,-48),(83.5,89,320,2200,-54),(88,104,80,400,-50),(102,115,210,590,-50),(111,132,110,1040,-46),(129,148,115,620,-49),(145,174,310,1400,-54),(169,179,60,300,-50),(177,185,72,610,-42),(184,199,82,570,-49),(194,211,42,272,-48),(209,221,66,980,-43),(220,262,230,1180,-52),(261,277,100,670,-48),(271,280,180,1120,-51)]:
  location(y,a,b-a,l,h,g)
 for t,d,g in [(3,1.2,-49),(32,.82,-44),(35.7,.74,-41),(43.33,.9,-42),(53.3,1.2,-33),(57.2,.95,-39),(75.48,1.3,-43),(80.37,1.23,-40),(101.22,1,-44),(112.3,1,-49),(145.92,.8,-48),(181,.6,-47),(195.5,.51,-46)]:
  x=decode(proj/'Sound/ScatterNoise1.mp3',sr)[sm(t%5):sm(t%5)+sm(d)]
  z=sosfilt(butter(2,[550,4700],'band',fs=sr,output='sos'),x,axis=0)
  add(y,z*env(d,.09,d*.57)[:,None],t,db(g)/(np.std(z)+1e-7))
def hit(y,t,pitch,g,pan=.1,metal=False):
 for factor,loss in [(1,0),(1.535,5),(2.16,11),(3.39,17)]:
  atom(y,t,.98 if metal else .42,g-loss,pitch*factor,pitch*factor*.97,pan,.002,.26,5 if metal else 10)
 air(y,t,.105,780,4500,g-11,pan,.001,.095)
def effects(y):
 for i,c in enumerate(plan['cuts']):
  code=c['sound'];t=c['a'];d=c['b']-t;m=t+d*.53
  if code=='fire':continue
  tracklog.append([c['shot'],round(t,4),code])
  if code in ('wood','timber','stone','chisel','lever','ratchet','touch','keys','locks','unlocks'):
   times={'locks':[39.3333333333,39.7916666667,40.3333333333],'unlocks':[133.5416666667,133.9166666667,134.3333333333],'keys':[202.75, 204.45833333333334, 205.91666666666666],'lever':[31.81],'touch':[172.25],'ratchet':[m-.23,m,m+.22],'chisel':[m-.51,m+.05,m+.41]}.get(code,[m])
   assert all(t<=q<c['b'] for q in times)
   tracklog[-1].extend(round(q,6) for q in times)
   for j,s in enumerate(times):
    pitch={'touch':195,'locks':95,'unlocks':148,'keys':323,'timber':59,'stone':120,'wood':132,'chisel':410}.get(code,177)
    gain={'locks':-21,'unlocks':-26,'touch':-44,'wood':-35,'keys':-29,'chisel':-35}.get(code,-27)
    hit(y,s,pitch*(1+j*.1),gain,(j-1)*.28,code in ('lever','locks','unlocks','keys','ratchet'))
    if code in ('locks','unlocks'):air(y,s-.28,.42,110,1200,-37,.16,.24,.12)
  elif code in ('warp','nova','arrival','break','ghost','crack','fail','sail','launch','pods','engine','iris'):
   core={'S21':67.5+32/24,'S28':89.75+18/24,'S55':189.25,'S57':195.5+34/24}
   at={'engine':core.get(c['shot']),'launch':95.58333 if c['shot']=='S29' else 98.04,'warp':49.125 if c['shot']=='S15' else c['b']-.44,'ghost':80.96,'break':52.08,'crack':78.9583333333,'fail':75.00,'nova':t+1.77,'arrival':t+1.6,'iris':37.0833333 if c['shot']=='S11' else c['b']-.56}.get(code,m)
   assert t<=at<c['b'],(c['shot'],code,t,at,c['b'])
   tracklog[-1].append(round(at,6))
   scale={'warp':-19,'nova':-21,'arrival':-24,'break':-19,'ghost':-20,'crack':-22,'fail':-31,'iris':-30,'engine':-29,'launch':-30,'sail':-34}.get(code,-31)
   atom(y,at-.82,.86,scale-8,51,184,-.18,.67,.08)
   atom(y,at,1.93,scale,85,30,.05,.027,1.41,1.04)
   air(y,at-.26,1.8,80,680,scale-11,.36,.28,1.5)
   if code in ('break','ghost','crack','nova','warp','launch'):
    for j in range(2):air(y,at-.17+j*.13,1.27,660 if code=='ghost' else 210,4300 if code in ('ghost','crack') else 1520,scale-16,.6*(-1)**j,.16,1.03)
   if code in ('break','crack'):
    for j in range(12):hit(y,at+rng.uniform(0,.93),rng.integers(144,970),scale-12-rng.uniform(1,6),rng.uniform(-.73,.73),True)
  elif code in ('signal','receive','project','spark','lockon','scan','dream','pair','answer'):
   s={'signal':32.21,'receive':200.12 if c['shot']=='S58' else t+.16,'pair':104.7,'lockon':182.87 if c['shot']=='S53' else t+1.11,'answer':160.48}.get(code,m-.53)
   assert t<=s<c['b']
   tracklog[-1].append(round(s,6))
   for j,f in enumerate((440,493.88,554.37)):
    atom(y,s+j*.218,.83,-34-j*.9,f*1.987,f*2.016,.51-j*.52,.039,.71)
   air(y,s-.35,1.8,900,4730,-48,-.12,.42,1.25)
  elif code in ('breath','sigh','air','water','sand'):
   g=-39 if code in ('breath','sigh') else -44
   air(y,m-.41,1.2,275,1650,g,.2,.39,.73)
   if code=='water':
    for j in range(5):
     v=rng.uniform(260,680)
     atom(y,t+.3+rng.random()*(d-.7),.17,-45,v,v*1.91,rng.uniform(-.71,.71),.013,.13)
 air(y,134.38,2.22,57,286,-36,.25,.59,.83)
 for pos in [28.04,30.75,38.06,106.91,119.67,132.31,139.7,142.68,155.9,158.7,162.7,168,173.2,185.94,188.3,191.27,197.21,201.29,214.65,215.48]:
  air(y,pos,.42,220,2100,-46,.21,.085,.33)
def mix():
 y=np.zeros((D*sr,2),'f');room(y);write('Ambience',y)
 z=np.zeros_like(y);effects(z);tails(z);write('Foley',z)
 w=sf.read(A/'Score.wav',dtype='float32')[0]
 mix=w+y+z
 peak=float(abs(mix).max());gain=min(.839/peak,1.1)
 mix*=gain;mix[-sm(.28):]*=np.linspace(1,0,sm(.28))[:,None]
 write('Mix',mix)
 meta=dict(rate=sr,duration=D,output_gain=gain,tracks=['Score','Ambience','Foley'],events=tracklog)
 (A/'Routing.json').write_text(json.dumps(meta,indent=2))
 print('pass',len(mix),peak,gain)
if __name__=='__main__':mix()
