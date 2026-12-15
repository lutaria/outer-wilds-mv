"""Build 48 kHz stems from local authorized inputs only. Times in seconds."""
from pathlib import Path
import os,sys,json,csv,subprocess,math
sys.path.insert(0,'Scripts/lib')
import numpy as np,soundfile as sf,scipy.signal as ss
from cut import F,tc
from ensemble import performance
sr=48000;T=F/30;L=F*1600
outdir=Path(os.getenv('MIX_DIR','Audio'));outdir.mkdir(exist_ok=True)
root=Path('../../..');np.random.seed(345)
pi=np.pi
def blank():return np.zeros((L,2),np.float32)
def read(path,st,dur):
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-ss',str(st),'-i',str(path),'-t',str(dur),'-ar',str(sr),'-ac','2','-f','f32le','-'])
 return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def fade(a,at=.012,rel=.08):
 for x,tm in [(a,at),(a[::-1],rel)]:
  h=min(len(x),round(tm*sr));r=np.linspace(0,1,h,dtype='f')**1.55
  if a.ndim==2:x[:h]*=r[:,None]
  else:x[:h]*=r
 return a
def panput(a,at,x,v=1,p=0):
 k=round(at*sr);q=min(L-k,len(x));w=x[:q]
 if w.ndim==1:w=w[:,None]
 a[k:k+q]+=w*(np.array([math.sqrt(1-p),math.sqrt(1+p)],np.float32)*v)
def env(a,points):
 for (x,v0),(y,v1)in zip(points,points[1:]):
  p,q=round(x*sr),min(len(a),round(y*sr))
  if q>p:a[p:q]*=np.linspace(v0,v1,q-p,dtype='f')[:,None]
def times(d):return np.arange(round(d*sr),dtype='f')/sr
def filt(x,h,kind='lowpass',n=2):return ss.sosfilt(ss.butter(n,h,kind,fs=sr,output='sos'),x,axis=0).astype('f')
def noise(d,low=55,high=2200):
 a=filt(np.random.randn(round(d*sr)).astype('f'),[low,high],'bandpass')
 return a/(np.std(a)+.00001)
def tone(d,f,mode):
 t=times(d);ph=2*pi*f*t;sin=np.sin
 if mode=='banjo':
  x=(sin(ph)+.61*sin(ph*2.003)+.36*sin(ph*3.009)+.23*sin(ph*4.02)+.13*sin(ph*7.014))*np.exp(-t*7)+.13*noise(d,1200,6800)*np.exp(-t*63)
  return fade(x,.003,.09)
 if mode=='chime':
  x=(sin(ph)+.42*sin(ph*2.01)+.16*sin(ph*2.97)+.09*sin(ph*4.16))*np.exp(-2.68*t)
  return fade(x,.006,.13)
 if mode in ('wind','flute','whistle'):
  v=ph+.24*sin(t*pi*9)*np.minimum(1,t*3)
  x=sin(v)+(.15 if mode!='whistle'else .06)*sin(v*2.005)+.043*sin(v*3)+.031*noise(d,2000,7200)
  return fade(x*(1+.033*sin(t*33)),min(.12,d*.26),min(.28,d*.4))
 if mode in ('cello','reed'):
  v=ph+.23*sin(t*pi*9.4)*np.minimum(1,t*4)
  x=sum((.62 if j%2==0 else 1)*sin(v*j+.27*j)/(j**1.25) for j in range(1,13 if mode=='cello' else 8))
  x=x+.34*sin(ph*1.006)+.04*noise(d,550,4900)
  return fade(x,min(.12,d*.26),min(.24,d*.36))
 if mode=='skin':
  return fade((sin(ph+5*(1-np.exp(-52*t)))+.43*sin(1.55*ph))*np.exp(-19*t)+.27*noise(d,400,3900)*np.exp(-45*t),.001,.052)
 return fade(sin(ph)+.24*sin(ph*2.003)+.1*sin(3.003*ph),min(.37,d*.21),min(.74,d*.37))
def midi(n):return 440*2**((n-69)/12)
def reverb(a,wet=.09):
 # decorrelated early reflections, then a filtered exponential diffuse tail
 for j in [0,1]:
  rng=np.random.default_rng(280+j);t=times(1.86);ir=filt(rng.normal(size=len(t)).astype('f'),4700)*np.exp(-4.1*t);ir[:1300]=0;ir*=wet/np.sqrt((ir*ir).sum())
  for dt,v in [(.034,.69),(.073,.52),(.107,.46),(.144,.27),(.207,.2)]:ir[int(sr*(dt+.004*j))]+=v*wet
  a[:,j]+=ss.oaconvolve(a[:,j],ir)[:len(a)]
def save(n,x):
 print(n,float(abs(x).max()),float(np.sqrt(np.mean(x*x))),flush=True);sf.write(outdir/(n+'.wav'),x,sr,subtype='FLOAT')
music=blank()
cues=[(13,0,0,39.0,.69,.48,2.6),(13,40.48,54.95,13.46,.71,.32,1.28),(6,21.818,74.6,19.25,.91,.48,2.4),(13,60.72,102.16,21.46,.66,1.34,1.41),(6,189.09,122.52,16.98,1.1,.93,1.79),(13,86.747,142.75,60.1,.85,1.84,6.81),(6,164.5,194.9,23.12,.89,2.52,1.68),(15,0,221,45.12,.76,.12,1.23),(6,311.98,263.8,14.2,.97,2.14,1.19)]
with open(outdir/'Cues.csv','w',encoding='utf-8-sig')as fp:
 w=csv.writer(fp);w.writerow('文件 源入秒 源出秒 成片入 成片出不含 系数 淡入秒 淡出秒'.split())
 for i,st,at,d,g,r1,r2 in cues:
  path=next((root/'Music/MikoWorks/mp3').glob(f'{i}. *mp3'))
  x=read(path,st,d);panput(music,at,fade(x,r1,r2),g);w.writerow([path.name,st,round(st+d,3),tc(round(at*30)),tc(round((at+d)*30)),g,r1,r2])
env(music,[(0,.87),(15,1),(20,.6),(26,.53),(32,.74),(39,.62),(55,.81),(65,1),(68,.4),(74,1),(94,.82),(103,.87),(130,1),(147,.68),(158,.86),(168,.88),(173,1.04),(176,.86),(180,.59),(183,.21),(187,.41),(194,.55),(203,.58),(211,.91),(218,.8),(221,1),(264,.98),(270,1.18),(278,1)])
save('01_Piano',music)
relay=blank()
def motive(j,mode,base,vol=.05,spacing=.381,side=0):
 for k,n in enumerate([0,5,7]):
  d=1.7 if mode=='chime' else [.48,.62,1.17][k]
  panput(relay,j+spacing*k,tone(d,midi(base+n),mode),vol*[.87,1,.8][k],side+.12*(k-1))
for args in [(8.98,'wind',73,.029),(39.75,'wind',73,.093,.46,-.14),(42.24,'wind',73,.052,.46,.1),(49.86,'wind',61,.041,.41),(55.24,'chime',73,.104,.46,.19),(77.29,'chime',61,.048,.36),(115.56,'chime',73,.068,.3),(120.75,'banjo',61,.084,.42),(128.07,'chime',73,.032),(151.87,'wind',73,.028,.56),(156.21,'wind',73,.069,.46),(161.57,'chime',73,.062,.46),(167.29,'banjo',61,.07,.45),(171.56,'wind',73,.047,.36),(171.56,'chime',85,.041,.36),(171.56,'cello',49,.042,.36),(201.69,'chime',74,.065,1.2),(260.64,'wind',74,.032,.35),(260.64,'banjo',62,.063,.35),(260.64,'chime',74,.036,.35)]:motive(*args)
for at,d,n,v in [(0,7,38,.015),(15.6,6,42,.022),(20,6,37,.016),(27,6.4,42,.016),(32.9,6.5,37,.016),(41.3,4.2,42,.023),(47.1,4.7,37,.024),(56,7.1,42,.017),(70,3.6,38,.015),(77,5.1,36,.018),(82,6.1,41,.017),(88,5.4,43,.019),(102,6,38,.017),(107.55,7,42,.023),(113,5,45,.021),(141,5.8,37,.018),(153,6.4,42,.018),(156.6,6,49,.018),(164,5,47,.019),(170,7,42,.031),(188.1,5.2,37,.016),(198,7,38,.017),(209,8,36,.028),(266.4,7,36,.031)]:
 panput(relay,at,tone(d,midi(n),'pad'),v,-.27);panput(relay,at+.12,tone(d,midi(n+12)*1.004,'pad'),v*.54,.31)
reverb(relay,.114);env(relay,[(49.9,1),(51.05,1),(51.14,0),(54.92,0),(55,1)])
save('02_Signal',relay)
band=blank()
for (who,notes),(mode,vol,pan)in zip(performance().items(),[('banjo',.08,.21),('skin',.119,-.24),('flute',.029,-.45),('reed',.024,-.18),('whistle',.016,.47),('chime',.031,-.26),('cello',.06,.31)]):
 stem=np.zeros((sr*50,2),np.float32)
 for x,d,n,v in notes:
  panput(stem,x,tone(d+.042,midi(n),mode),vol*v,pan)
 sf.write(outdir/(who+'_221s.wav'),stem,sr,subtype='PCM_24')
 panput(band,221,stem)
reverb(band,.12);save('03_Ensemble',band)
fx=blank();space=blank()
def rumble(at,d,f,vol,pan=0,rise=False):
 t=times(d);z=1-np.exp(-t*3);v=np.sin(pi*2*(f*t+f*.61*z))+.22*np.sin(2*pi*(f*2.01*t+.3*z))+.21*noise(d,42,240)
 if rise:v=v[::-1].copy()
 panput(fx,at,fade(v,d*.46 if rise else .021,.1 if rise else d*.8),vol,pan)
def air(at,d,lo,hi,vol,pan=0,attack=.38):
 panput(space,at,fade(noise(d,lo,hi),d*attack,d*(1-attack)),vol,pan)
def click(at,f=212,v=.082,pan=0):
 t=times(.51);z=(np.sin(2*pi*t*f)+.48*np.sin(2*pi*t*f*1.486)+.26*np.sin(2*pi*t*f*2.73))*np.exp(-19*t)+noise(.51,220,5200)*.47*np.exp(-67*t)
 panput(fx,at,fade(z,.002,.056),v,pan)
def source(which,at,d,v,offs=0):
 x=read(root/'Sound'/which,offs,d);x*=v/(.000001+np.std(x))
 if which=='fire.wav':
  # Soften only the short, sharp cracks in the supplied fire recording.
  x=.068*np.tanh(filt(x,6050,'lowpass',4)/.068)
 panput(space,at,fade(x,min(.47,d*.23),min(1,d*.3)))
for at,d,v in [(25.9,3.72,.013),(32.6,3,.008),(52.45,2.4,.006),(117.72,9.7,.011),(139.1,3.3,.014),(166.75,3.3,.011),(217.68,24.41,.017),(240.84,25.7,.012)]:source('fire.wav',at,d,v)
for at,d in [(38.5,.53),(41.7,.77),(45.98,.51),(55,.43),(63.8,1.96),(67.79,1.8),(69.51,.33),(93.87,1.71),(96.16,1.08),(110.3,.76),(152.1,2.31),(207.87,.78)]:source('ScatterNoise1.mp3',at,d,.0065,2.32)
for at,d,f,v,pan,r in [(9,3,72,.02,0,1),(14.8,1.6,52,.095,.27,0),(15.65,4.6,52,.04,0,1),(19.67,3.51,43,.063,0,0),(25.03,1.68,61,.063,-.2,0),(38.67,1,57,.037,0,1),(39.77,2.6,73,.046,0,0),(45.96,1.36,57,.089,0,0),(47.9,1.36,48,.062,0,0),(55.1,2.4,65,.045,0,0),(60,3.65,57,.099,0,1),(63.7,2.16,44,.138,0,0),(65.74,3.09,52,.19,-.31,0),(68.52,2.4,44,.079,.31,0),(84.97,1.19,63,.06,0,0),(90.18,1.37,50,.081,0,0),(94.74,2.27,58,.113,0,0),(96.64,1.68,42,.147,0,0),(102.41,1.84,47,.071,0,1),(104.23,2.6,46,.111,0,0),(108.85,2.44,52,.087,0,0),(141.34,2.5,67,.033,0,0),(144.72,2.83,67,.058,0,0),(152,3.61,63,.024,0,1),(169.57,3.12,52,.039,0,1),(172.82,3.45,61,.037,0,0),(191.67,2.34,52,.054,0,0),(199.72,2.6,57,.064,0,0),(205.43,3.41,57,.078,0,1),(208.58,3.88,44,.118,0,0),(215,2.46,43,.047,0,1),(267.24,2.93,48,.071,0,1),(269.97,5.42,47,.089,0,0)]:rumble(at,d,f,v,pan,r)
for at in [5.5,6.3,13,14.4,14.62,14.87,23.9,24.3,25.27,38.1,38.78,39.14,45.91,46.32,49.18,49.99,50.9,51.79,55,58.44,60.18,65.73,65.96,66.26,66.83,68.3,68.62,71.1,71.39,71.64,76.2,78.6,79.43,81.36,83.87,84.03,84.29,84.51,84.82,91.82,93.4,94,94.38,96.75,107.16,109.05,116.2,119.24,119.58,119.91,124.5,129.87,132.3,142.6,143.46,144.39,145.3,146.5,150.98,153.4,155.42,190.94,191.76,198.34,199.81,200.21,201.7,202.91,204.1,209.15]:
 lock=(49<at<52 or 142<at<145.5);click(at,113 if lock else np.random.uniform(162,563),.135 if lock else .052,np.random.uniform(-.38,.38))
 if lock:click(at+.067,82,.124);rumble(at,.65,54,.114)
for i in range(13):click(111.22+3.92*(i/13)**.73,490+50*i,.032,.29*math.sin(i))
for at,d,lo,hi,v in [(0,14,130,900,.005),(12.3,3,320,2200,.011),(16.3,4.75,150,1240,.013),(24.7,6.74,200,1360,.005),(32.8,1.22,370,2000,.009),(36.82,1.34,247,1067,.006),(39.7,3.6,280,1400,.009),(43.4,2,220,1670,.008),(48,1.22,280,1537,.009),(61.23,4,180,2120,.021),(65.37,2.74,90,2850,.047),(70.36,3.13,160,1170,.008),(78.32,7.39,226,1200,.004),(93.81,1.61,2300,7550,.012),(95.9,2.1,100,4000,.029),(103.6,2.71,118,2777,.023),(109.06,1.19,420,2600,.024),(115.23,2.71,62,560,.011),(127.43,11.32,250,1190,.005),(142.09,4.52,96,551,.011),(150.2,1.1,345,2210,.007),(153.87,3.9,255,1220,.008),(157.3,1.06,270,1750,.009),(171.27,4.7,205,1362,.01),(181.04,1.04,274,1130,.009),(184.44,1.9,197,1220,.006),(187,3.11,82,410,.013),(195,2.3,144,1471,.009),(206.4,4.89,205,3050,.023),(212,5.91,124,1260,.012),(266.83,6.94,120,1967,.019)]:air(at,d,lo,hi,v)
reverb(fx,.13);save('04_Mechanics',fx);save('05_Air_Fire',space)
mix=music+relay+band+fx+space
mix=filt(mix,27,'highpass')
# Shared stereo gain and soft safety ceiling. Leave a quiet tail for the last piano release.
env(mix,[(0,0),(.23,1),(97.81,1),(98.41,.13),(100,.11),(101.94,.91),(102.31,1),(276.61,1),(277.98,0),(278,0)])
mix=.887*np.tanh(1.54*mix)
print('Master',len(mix),np.max(abs(mix),axis=0),np.std(mix,axis=0),flush=True)
sf.write(outdir/'Answer.wav',mix,sr,subtype='PCM_24')
