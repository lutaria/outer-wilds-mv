"""Local 48 kHz stereo score. Rerender with python3 Scripts/score.py."""
from music_map import *
import scipy.signal as sig, csv, hashlib
from timeline import tc
SR=48000
samples=lambda s:round(SR*s)
clock=lambda d:np.arange(samples(d))/SR
amp=lambda db:10**(db/20)
startconcert=140.60
motif_in=110.64
root=R
rng=np.random.default_rng(3421123)
TAU=2*np.pi
bus=np.zeros((samples(170),2),'f')
def fade(t,d,attack,release):
 return np.sin(np.pi*.5*np.clip(np.minimum(t/max(.000001,attack),(d-t)/max(.000001,release)),0,1))**2
def add(s,x,gain=1,pan=0):
 if x.ndim==1:
  x=x[:,None]*np.sqrt([[1-pan,1+pan]])
 left=samples(s);i=max(-left,0);a=max(left,0);b=min(len(bus),left+len(x))
 if b>a:bus[a:b]+=x[i:i+b-a]*gain
def write(name,x):
 subprocess.run(['ffmpeg','-loglevel','error','-nostdin','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le','Audio/'+name+'.wav'],input=x.astype('f',copy=False).tobytes(),check=True)
def stem(name,wet=.0,tail=1.):
 if wet:
  t=clock(tail)
  for i in range(2):
   noise=rng.normal(size=len(t))
   h=sig.sosfilt(sig.butter(2,[160,5200],'bandpass',fs=SR,output='sos'),noise)
   h*=np.exp(-6*t/tail)*np.minimum(1,t/.03);h/=np.linalg.norm(h)
   h[:samples(.019)]=0
   bus[:,i]+=wet*sig.oaconvolve(bus[:,i],h.astype('f'))[:len(bus)]
 print(name,'pk',np.max(abs(bus)),flush=True)
 assert np.max(abs(bus))<1
 write(name,bus)
 bus.fill(0)
def excerpt(path,pos,duration):
 raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(pos),'-t',str(duration),'-i',str(path),'-af','aresample=48000:resampler=soxr:precision=24','-ac','2','-f','f32le','-'])
 return np.frombuffer(raw,'f').reshape(-1,2)[:samples(duration)].copy()
def cue(index,src,a,b,level,fadein=.08,fadeout=.4,env=None):
 name=names[index];d=b-a
 x=excerpt(M/'mp3'/(name+'.mp3'),src,d)
 t=np.arange(len(x))/SR
 vol=fade(t,d,fadein,fadeout)*amp(level)
 if env:vol*=amp(np.interp(t+a,*zip(*env)))
 x*=vol[:,None]
 add(a,x)
 cues.append([name,round(src,5),round(src+d,5),tc(round(a*30)),tc(round(b*30)),a,b,level,fadein,fadeout,str(env or '')])
def noise(t,lo,hi):
 out=sig.sosfilt(sig.butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))
 return out/(np.std(out)+1e-8)
def tone(voice,s,n,d,db,pan=0):
 t=clock(d);f=440*2**((n-69)/12);z=TAU*f*t
 if voice in ('reed','bow','pipe','hum','whistle'):
  z+=np.sin(TAU*(4.6+.1*(n%7))*t)*np.minimum(1,t/.3)*(.3 if voice=='bow' else .19)*f/550
  z-=np.exp(-44*t)*.64
  harm={'reed':[1,.55,.36,.22,.16,.105,.08,.064,.048,.02],'bow':[1,.44,.29,.32,.23,.14,.10,.057,.043,.03,.019,.013],'pipe':[1,.18,.052,.012],'hum':[1,.012,.105],'whistle':[1,.031,.01]}[voice]
  x=sum(v*np.sin((k+1)*z+.4*k) for k,v in enumerate(harm))
  if voice in ('pipe','reed','bow','whistle'):x+=noise(t,1300,5400)*(.022 if voice!='bow' else .038)
  if voice=='bow':x+=.24*np.sin(z*1.0031)+.135*np.sin(z*1.992)
  x*=fade(t,d,min(d*.28,.165 if voice=='bow' else .072),min(d*.4,.23))*(.9+.08*np.sin(36*t))
 elif voice=='pluck':
  x=sum((.92**k)*np.sin(z*k*np.sqrt(1+.000026*k*k)) * np.exp(-t*(3.9+k*.85))*np.sin(.228*k)*2.8/k for k in range(1,15))
  x+=noise(t,1600,7300)*.13*np.exp(-t*145)
  x*=fade(t,d,.0015,.04)
 elif voice in ['chime','key','glass','log']:
  ratios={'chime':[1,2,3.006,4.1,6.03],'key':[1,2.01,4.03,7.91],'glass':[1,1.002,2.001,3.002],'log':[1,1.483,2.12,3.92]}[voice]
  k0={'chime':2.15,'key':3.2,'glass':1.26,'log':12}[voice]
  x=sum((.57**k)*np.sin(r*z)*np.exp(-t*k0*(1+k*.72)) for k,r in enumerate(ratios))
  x*=fade(t,d,.043 if voice=='glass' else .002,.08)
 else:raise ValueError(voice)
 add(s,x,amp(db),pan)
def signal(s,voice,base,level,spacing=.36,pan=0,end=None,third=4):
 for k,n in enumerate([0,7,third]):
  a=s+spacing*k;d=[1.4,1.15,2.25][k]
  if end:d=min(d,end-a)
  if d>.03:tone(voice,a,base+n,d,level+[0,-2.5,-1][k],pan+.08*(k-1))
def drum(s,g,pan=-.4,pitch=108):
 t=clock(.44);z=TAU*(pitch*t+2.3*(1-np.exp(-50*t)))
 x=(np.sin(z)*np.exp(-13*t)+.42*np.sin(z*1.59)*np.exp(-23*t)+noise(t,190,4200)*.34*np.exp(-93*t))
 add(s,x*fade(t,.44,.0018,.04),amp(g),pan)
def fx(s,d,db,lo,hi,attack,release,pan=0,tail=0):
 t=clock(d)
 add(s,noise(t,lo,hi)*fade(t,d,attack,release)*np.exp(-tail*t),amp(db),pan)
def glide(s,d,f,g,db,attack=.03,release=.24,pan=0):
 t=clock(d);x=sig.chirp(t,f,d,g,'logarithmic',phi=-90)
 add(s,x*fade(t,d,attack,release),amp(db),pan)
def room():
 # Cascades of narrow band filtered air, underwater resonances, and attenuated fire.
 for s,d,db,lo,hi in [(0,10.7,-45,113,1050),(10.3,9,-44,60,300),(18,3.4,-43,900,2600),(20.1,16.2,-47,95,480),(35.9,5,-52,240,820),(38.4,8.2,-46,280,800),(47.2,3,-45,130,690),(50,13,-46,160,1020),(68,10,-48,37,194),(77.3,8.9,-44,310,1460),(85,7.7,-45,180,540),(91.6,25.3,-49,103,706),(117.6,4.2,-42,70,300),(120,16,-46,103,300),(136.5,5,-43,90,840),(140.3,23.6,-48,140,1000)]:
  for pan in [-.75,.75]:fx(s,d,db-3,lo,hi,.6,1.,pan)
 for s,d,db,pos in [(15.4,5.35,1,6),(21,2,-5,11),(34,4.6,-5,18),(91.7,5,3,2),(98,5.4,0,11),(113.4,4.3,1,17),(140.14,23.1,6.5,2)]:
  x=excerpt(root/'Sound/fire.wav',pos,d);t=np.arange(len(x))/SR
  add(s,x*fade(t,d,.32,1.14)[:,None],amp(db))
 for s,d,db,pos in [(1.7,.98,-28,0),(12.88,.55,-25,1),(23.6,.4,-27,6),(28.7,.9,-23,5),(38.23,1.2,-22,7),(46.8,.72,-17,4),(61.2,.91,-19,11),(65.2,.5,-19,10),(103.2,1.6,-27,3),(118,1.1,-25,16),(133.9,.8,-25,24)]:
  x=excerpt(root/'Sound/ScatterNoise1.mp3',pos,d);t=np.arange(len(x))/SR
  add(s,x*fade(t,d,.045,.26)[:,None],amp(db))
def voices():
 signal(1.56,'glass',66,-40,.44,-.5)
 for a,k in [(11,42),(13.5,38),(17.6,42),(20.5,40),(22.4,42)]:tone('bow',a,k,3.3,-35.5,-.1)
 signal(26.08,'pipe',66,-24,.415,-.17)
 signal(26.12,'glass',54,-28,.415,.2)
 signal(32.81,'pipe',66,-33,.52,.1,35.04)
 signal(38.63,'chime',66,-22,.415,.22)
 signal(38.62,'glass',54,-32,.415,-.2)
 for i in range(8):tone('log',50.12+i*.91,53+(i%3)*2,1.,-31+i*.5,(i%2-.5)*.48)
 for i in range(13):
  a=70.64+i*.51
  tone('log',a,54+(7 if i%2 else 0),.6,-35+i*.72,(i%3-1)*.32)
 signal(76.36,'chime',66,-28,.24,.1)
 signal(80.65,'pluck',66,-26,.415,-.15)
 signal(84.13,'pluck',54,-28,.415,-.23)
 signal(90,'key',66,-34,.37,.1)
 for i,s in enumerate([95.9,96.13,96.44]):tone('glass',s,[66,73,70][i],1.5,-34,.3-i*.3)
 signal(101.84,'pipe',66,-29,.415,-.36)
 signal(104.74,'chime',66,-28,.415,.32)
 signal(106.35,'pluck',54,-23,.415,-.17)
 for s,voice,base,level,pan in [(108.12,'pipe',66,-28,-.4),(108.13,'chime',78,-33,.46),(108.17,'pluck',54,-23,.2),(110.55,'bow',54,-25.5,-.2),(110.59,'glass',66,-33,.23)]:signal(s,voice,base,level,.42,pan)
 signal(118.94,'chime',65,-29,.28,.03)
 for j,s in enumerate([130.13,130.84,132.37]):tone('chime',s,[65,72,69][j],1.21,-27,.03+(j-1)*.08)
 for a in [136.55,137.41,138.22]:
  tone('glass',a,[67,74,71][[136.55,137.41,138.22].index(a)],2.3,-30,.24)
def play():
 # Concert bar 1 = time 112.60691 in the source MIDI. Independent stems, never a repeated loop.
 notes=json.load(open('Edit/music1.json'))['notes']
 z=112.60691
 for k,(a,b,n,v) in enumerate([r for r in notes[7] if z-.001<=r[0]<z+22.41]):
  s=startconcert+a-z
  if s>=144.2:
   drum(s,-24 if k%4==0 else -29,-.35,91 if k%2==0 else 125)
   if k%4 in [1,2]:drum(s+.352,-35,-.28,162)
  tone('pluck',s,n,1.2,-30,.12)
 # First close-up, palm contacts measured in the native take. The quieter strokes sit between MIDI accents.
 # A soft half-beat pickup bridges the Eye to the first visible downstroke.
 drum(startconcert-.351,-32,-.37,117)
 hits=[10,14,20,22,28,32,37,41,45,50,54,59,61,65,69,73,78,80,85,89,91,96]
 for k,f in enumerate(hits):
  when=startconcert+(f-10)/24
  down=f in (10,28,45,61,78,96)
  drum(when,(-24 if f==10 else -28) if down else (-35 if k%2 else -38),-.37+(.055 if k%2 else -.055),101 if down else 141+(k%2)*25)
 stem('Chert',.059,.57)
 mel=[r for r in notes[6] if z-.001<=r[0]<z+22.41]
 for j,(a,b,n,v) in enumerate(mel):
  s=startconcert+a-z+(2/24 if j==0 else 0)
  tone('pluck',s,n,1.03,-25+(v-95)*.058,.19)
  if j in (0,3,11,14,22,33):tone('pluck',s+.014,n+12,.83,-34,.3)
 stem('Riebeck',.085,.91)
 high=[r for r in notes[5] if z-.001<=r[0]<z+22.41 and r[2]>=71]
 for a,b,n,v in high:
  s=startconcert+a-z
  if s>=143.6:tone('pipe',s,n,min(1.23,b-a+.08),-30.5+(v-90)*.035,-.5)
 stem('Gabbro',.106,1.14)
 for j,(a,b,n,v) in enumerate(mel):
  s=startconcert+a-z
  if s>=145 and j%11 in (0,1,2,4,7,10):
   tone('reed',s+.012,n-12,min(.79,b-a+.05),-34+(v-90)*.03,.3)
 stem('Feldspar',.07,.7)
 for j,(a,b,n,v) in enumerate(mel):
  s=startconcert+a-z
  if s>=146.2 and j%11!=3:tone('whistle',s+.026,n+12,min(.62,b-a+.065),-37 if j%11 else -34,.43)
 stem('Esker',.118,1.05)
 for a,b,n,v in notes[3]:
  if z+7.25<a<z+22.39 and n>=55:
   s=startconcert+a-z
   tone('key',s+.012*(n%5),n,1.94,-34+(v-96)*.05,-.27)
 for a,b,n,v in mel:
  if a>=z+7.4:tone('key',startconcert+a-z,n,1.1,-30,-.24)
 stem('Solanum',.105,1.23)
 for a,b,n,v in high:
  s=startconcert+a-z
  if s>=150.92:tone('bow',s-.024,n-24,min(1.36,b-a+.13),-28,.39)
 signal(155.34,'bow',55,-31,.35,.35)
 signal(162.97,'glass',60,-36,.36,-.1)
 stem('Prisoner',.11,1.55)
def music():
 global cues
 cues=[]
 cue(0,0,.14,25.96,1.1,1.15,1.45,[(0,-1),(8,1),(12,-4),(17,-7),(20,-4),(23,-6),(25,-10)])
 cue(0,28.9156,29.34,35.055,-4,.22,.095,[(29.34,-4),(31.1,-1),(33.14,0),(35,-7)])
 cue(0,46.265,38.61,47.27,.3,.33,.31,[(38.61,-4),(40.81,-2),(42.35,1),(44.54,1),(46.4,-5)])
 cue(2,21.81818,49.85,62.49,1.9,.18,1.13)
 cue(0,60.7229,69.54,90.88,.15,.76,2.7,[(70,-5),(76,1),(80,-2),(84,0),(88,-4)])
 cue(0,93.9759,87.5075,114.72,-1.28,2,1.19,[(87,-5),(95,-4),(98,-1),(99.08,-4.4),(102.2,-3),(105,-2.2),(108.2,0),(110.64,.6),(112.5,.4),(113.43,-2)])
 cue(2,160,117.87,140.65,1.66,.52,1.6,[(117.87,-2),(124,.5),(129,0),(132,-1),(134,0),(136.45,1.8),(139,-1)])
 cue(1,112.607,startconcert,163.06,-3.7,.25,.37,[(140.6,-11),(143,-8),(146,-6),(148.21,-4),(151,-3),(155.31,1.4),(160,1.2),(162.5,-1)])
 cue(2,317.98,162.78,170,6.5,.16,.27)
 with open('Audio/Cues.csv','w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(['track','source_in','source_out','tc_in','tc_out','film_in','film_out','gain_dB','fade_in','fade_out','gain_envelope_time_db']);w.writerows(cues)
 stem('Music')
if __name__=='__main__':
 music();voices();stem('Signal',.112,2.03);play();room();stem('Ambience')
