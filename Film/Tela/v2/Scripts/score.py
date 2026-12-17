"""Music conform. All sample times referenced to picture zero, stereo 48 kHz."""
from analyze import ROOT as W,proj,decode
import csv,sys
from pathlib import Path
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
A=W/'Audio';sr=48000;D=280; beat=60/83; bar=4*beat; shift=16*bar; release=29*bar
E='13. Echoes of the Eye'; T="15. Travelers' Encore";B='6. 14.3 Billion Years'
def sm(t):return round(t*sr)
def db(g):return 10**(g/20)
def ramps(n,start,end,ctrl):
 return np.interp(np.linspace(start,end,n,endpoint=False,dtype='f'),*zip(*ctrl)).astype('f')
def add(y,x,t,gain=1.,pan=None):
 i=sm(t);n=min(len(y)-i,len(x));
 if n<=0:return
 if pan is not None:y[i:i+n]+=x[:n,None]*np.asarray([np.sqrt(1-pan),np.sqrt(1+pan)],'f')*gain
 else:y[i:i+n]+=x[:n]*gain
def tails(y):
 for side in range(2):
  for d,amp in [(0.039,.11),(.079,.085),(.148,.052),(.231,.047),(.347,.043),(.541,.036),(.887,.03),(1.294,.019),(1.703,.014)]:
   n=sm(d*(1.+.138*side));y[n:,side]+=y[:-n,1-side]*amp
 return y
def tone(y,t,p,d,g,kind='harp',pan=0):
 # Transient, partials, detuning and breath differ for each voice.
 attack,rel,dec,h,vib={'air':(.19,.52,.22,[1,.12,.05,.02],.007),'bell':(.003,.64,2.5,[1,.38,.16,.08,.035],0),'harp':(.004,.25,4.2,[1,.47,.21,.21,.14,.06,.04],0),'bow':(.13,.27,.18,[1,.55,.24,.16,.15,.11,.086,.06,.06],.011),'reed':(.043,.12,.44,[1,.22,.31,.07,.14,.05],.011),'flute':(.06,.092,.28,[1,.19,.024,.04],.008),'whistle':(.1,.135,.25,[1,.025],.015),'bass':(.14,.6,.24,[1,.26,.08],.002),'drum':(.002,.21,10,[1,.11,.08,.04],0)}[kind]
 u=np.arange(sm(d+rel),dtype='f')/sr
 hz=440.*2**((p-69)/12)
 phase=2*np.pi*hz*u+vib*(hz/7)*np.sin(2*np.pi*5.18*u)*np.minimum(1,u*3)
 if kind=='drum':phase+=9*(1-np.exp(-33*u))
 sig=np.zeros_like(u)
 for j,a in enumerate(h,1):
  sig+=a*np.sin(phase*j*(1+(.00046*j if kind in ['bell','harp'] else 0))+.12*j)*np.exp(-dec*u*(.36+.64*j))
 env=np.minimum(u/attack,1)*np.clip((d+rel-u)/rel,0,1)**1.6
 if kind in ('drum','flute','bow','reed','harp'):
  rng=np.random.default_rng(int(1.e3*t)+p)
  z=sosfilt(butter(2,[1200,5500],'band',fs=sr,output='sos'),rng.normal(size=len(u)).astype('f'))
  sig+=z*(.018+.4*np.exp(-u*86))*(1.6 if kind=='drum' else .55)
 add(y,(sig*env).astype('f'),t,db(g),pan)
def motif(y,t,k,g,trans=0,pan=0,step=beat,notes=(69,69,71,73)):
 for i,p in enumerate(notes):tone(y,t+i*step,p+trans,step*(.69 if i!=3 else 1.4),g+[0,-2,0,1][i],k,pan)
def source(y,title,t,offset,end,env):
 x=decode(proj/'Music/MikoWorks/mp3'/(title+'.mp3'),sr)[sm(offset):sm(end)].copy()
 amp=ramps(len(x),t,t+len(x)/sr,env)
 x*=amp[:,None];add(y,x,t)
def write(name,signal):
 sf.write(A/(name+'.wav'),signal,sr,subtype='PCM_24')
def compose():
 bed=np.zeros((D*sr,2),'f')
 source(bed,E,0,0,release+.95,[(0,0),(.018,.97),(14,.97),(21,.74),(27,.54),(30,.64),(34,.65),(36,.45),(39,.29),(40.47,.26),(40.59,.115),(42.98,.12),(43.38,.78),(50,1),(56,.9),(61,.97),(78,.94),(82.69,.83),(83.82,.55),(84.805,0)])
 source(bed,E,release+shift-.8,release-.8,150.6,[(release+shift-.8,0),(130.12,.62),(141,.57),(145,.86),(150,1.11),(162,1.14),(172,1.02),(183,.76),(194,0)])
 # Two measures of a common G before the seven voices meet. Original cover takes over on bar 56.
 source(bed,T,242.45-.5,157.01,180.68,[(241.95,0),(242.45,.58),(247,.67),(257,.74),(263.9,.64),(264.86,.45),(265.62,0)])
 source(bed,B,264.875-.44,310.4691,326.0341,[(264.435,0),(264.875,.99),(267,1.09),(275,1.12),(279.98,0)])
 write('Cover',bed)
 x=np.zeros_like(bed)
 motif(x,bar,'air',-32,0,-.44)
 motif(x,10*bar,'air',-30,-12,-.33)
 motif(x,11*bar,'flute',-22,0,-.4)
 motif(x,13*bar,'air',-24,0,-.28)
 x[sm(40.452):sm(40.49)]*=np.linspace(1,0,sm(40.49)-sm(40.452))[:,None];x[sm(40.49):sm(44)]=0
 tone(x,40.445,42,2.66,-35,'bass')
 motif(x,15*bar,'bell',-19,0,.4)
 motif(x,22*bar,'bell',-27,0,.27)
 # Extend the score using notes from the performed MIDI, leaving only its resonance after the wave.
 n13=np.loadtxt(W/'QA/notes13.csv',skiprows=1,delimiter=',')
 for i,(r,q) in enumerate([(42,49),(38,45),(40,47),(42,49),(38,45),(40,47),(42,49),(45,52),(38,45),(40,47),(42,49),(45,52),(38,45),(40,47),(45,52),(42,49)]):
  t=release+i*bar
  if i==0:
   tone(x,t,42,2.48,-43,'air',.15);continue
  g=[-44,-37,-33,-31,-29,-26,-26,-24,-27,-28,-29,-29,-30,-32,-35,-36][i]
  tone(x,t,r,bar*.95,g,'bass',-.15);tone(x,t+.09,q+12,bar*.92,g-6,'air',.29)
  for a,k,p,v,b in n13[(n13[:,4]<4)&(n13[:,1]==2)]:
   if i<3 and int(round(b*2))%4 or i>11 and int(round(b*2))%2:continue
   tone(x,t+a,int(p+r-42+12),.42,g-3+(v-56)*.035,'bell' if i<8 else 'harp',.25*np.cos(b+i))
  if i in (3,5,7):motif(x,t,'bell',g-2,0,.41,beat/2)
  if i in (8,10,12):motif(x,t,'harp',g+4,-12,-.28)
  if i==14:motif(x,t,'flute',-33,-12,.2)
 for i,k,pan,g in [(33,'air',-.42,-31),(34,'bell',.4,-27),(35,'harp',-.1,-27),(36,'air',-.4,-26),(38,'bell',.4,-24),(40,'harp',-.24,-23),(42,'bow',-.41,-27),(42,'bell',.41,-26),(42,'harp',0,-25)]:
  motif(x,shift+i*bar,k,g,-12 if k=='bow' else 0,pan,notes=(66,66,70,73))
 # Arrival develops the discovery phrase on a wider register, includes the change F# to G.
 arrival=220-14*bar
 for i,root in enumerate([42,38,40,42,38,40,42,45,38,40,42,43,48,43]):
  t=arrival+i*bar;g=[-36,-31,-30,-28,-27,-27,-25,-24,-23,-22,-20,-22,-24,-28][i]
  tone(x,t,root-12,bar,g-1,'bass',.1)
  for j,dp in enumerate([0,7,12,19]):tone(x,t+.1*j,root+dp,bar,g-6-.8*j,'bow' if j==1 else 'air',.27*(-1)**j)
  for j in range(8):
   note=root+[12,19,24,31,24,19,31,36][j]
   tone(x,t+j*beat/2,note,.46,g-1,'harp',.29*(-1)**j)
  if i in (3,7,10,12):motif(x,t,'bell',g-2,0,.37,notes=(69,69,71,73) if i<11 else (67,67,69,71))
 n15=np.loadtxt(W/'QA/notes15.csv',skiprows=1,delimiter=',')
 b=22.45/32
 for cyc in range(2):
  base=220+cyc*22.45
  for j in range(32):
   if not cyc or j<31:
    tone(x,base+j*b,38 if j%4==0 else 45,.16,-22 if j%4==0 else -28,'drum',-.41)
    if j%4==3:tone(x,base+(j+.5)*b,50,.12,-32,'drum',-.41)
  for a,k,p,v,q in n15:
   if k==2 and q<32:
    for kind,entry,octave,pan,g in [('harp',4,0,-.27,-20),('reed',12,-12,.17,-29),('whistle',16,12,.47,-32)]:
     if q>=entry or cyc:tone(x,base+q*b,int(p)+octave,.33+(q%1==0)*.15,g-(cyc*5),kind,pan)
   if k==4 and 128<=q<160 and p>=71 and (q>=136 or cyc):tone(x,base+(q-128)*b,int(p),.81,-29-cyc*4,'flute',-.05)
   if k==3 and 32<=q<64 and (q>=52 or cyc):tone(x,base+(q-32)*b,int(p),1.59,-25-4*cyc,'bell',.2)
   if k==7 and 64<=q<96 and p<50:tone(x,base+(q-64)*b,int(p),.51,-30-cyc*5,'bass',.06)
  if not cyc:
   # Track 3 has a four-beat rest at q52. Voice its q48 chord in the right hand on the four stone keys.
   keys=[int(p)+12 for _,k,p,_,q in n15 if k==3 and 48<=q<49]
   assert keys==[60,69,72,76]
   for j,key in enumerate(keys):tone(x,base+(20+j)*b,key,1.08,-24-j*.6,'bell',.2)
  for j in range(8):
   if j<6 and not cyc:continue
   for h,p in enumerate([(60,67),(59,67),(62,69),(59,66),(64,67),(60,67),(55,62),(59,67)][j]):
    tone(x,base+(4*j+2*h)*b,p,1.35,-27-3*cyc,'bow',.38)
  if cyc:motif(x,base+16*b,'bow',-27,-12,.38,b,notes=(67,67,69,71))
 tails(x)
 x[:sm(220)]*=.91;write('Voices',x)
 y=bed+x
 gain=min(.93/np.max(np.abs(y)),1.23)
 print('score gain',float(gain));write('Score',y*gain);(A/'score-gain.txt').write_text(str(float(gain)))
if __name__=='__main__':compose()
