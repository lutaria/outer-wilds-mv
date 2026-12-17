"""Complete playback-source checks. Always read encoded streams, not encoder counters."""
from timeline import *
import hashlib,subprocess as sp,re,time
sys.path.insert(0,str(W/'Scripts/lib'))
import numpy as np, cv2 as cv
cv.setNumThreads(2)
def capture(args):return sp.check_output(args)
def probe(p,*args):
 return json.loads(capture(['ffprobe','-v','error','-of','json',*args,str(p)]))
def levels(x):
 def db(n):return round(float(20*np.log10(max(1e-10,n))),3)
 return [dict(peak_dBFS=db(abs(v).max()),rms_dBFS=db(np.sqrt(np.mean(v*v))),dc=round(float(v.mean()),7),clips=int((abs(v)>=.999969).sum())) for v in x.T]
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def measure_audio(p,tag):
 x=np.frombuffer(capture(['ffmpeg','-loglevel','error','-xerror','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),'f').reshape(-1,2)
 assert all(np.isfinite(x).all(0))
 out=dict(samples=len(x),channels=levels(x),start_200ms=levels(x[:9600]),last_200ms=levels(x[-9600:]),windows={})
 for a,b in [(0,3),(26,29),(38,42),(65.9,68.4),(82,87),(107,114),(140.7,144.2),(153,160),(165,169),(169.97,170)]:
  if len(x)>=48000*b:out['windows'][str(a)+'-'+str(b)]=levels(x[round(a*48000):round(b*48000)])
 enc=sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(p),'-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
 Path('QA/Logs/'+tag+'-levels.txt').write_text(enc)
 summary=enc.split('Summary:')[-1]
 out['ebu']={name:float(re.search(pattern,summary)[1]) for name,pattern in [('LUFS',r'I:\s*([-\d.]+)'),('LU_range',r'LRA:\s*([-\d.]+)'),('dBTP',r'Peak:\s*([-\d.]+)')]}
 if len(x)>=48000*169:
  # Estimate codec priming and drift by local correlation against five short, separated master excerpts.
  from scipy.signal import correlate
  y=np.frombuffer(capture(['ffmpeg','-v','error','-i','Audio/Mix.wav','-ar','48000','-ac','2','-f','f32le','-']),'f').reshape(-1,2)
  out['offsets']=[]
  for t in [1,43,85,111,156,166]:
   a=t*48000;b=a+48000
   ref=y[a:b].mean(axis=1)
   dest=x[a-9600:b+9600].mean(axis=1)
   cc=correlate(dest.astype('d'),ref.astype('d'),mode='valid',method='fft')
   sums=np.cumsum(np.r_[0.,dest.astype('d')**2])
   normalized=cc/np.maximum(1.e-15,np.linalg.norm(ref.astype('d'))*np.sqrt(np.maximum(0,sums[len(ref):]-sums[:-len(ref)])))
   i=int(np.argmax(normalized))
   out['offsets'].append(dict(at=t,offset_samples=i-9600,corr=round(float(normalized[i]),7)))
 return out
def measure_video(p,tag,rows):
 first=int(rows[0]['first']);n=int(rows[-1]['last'])-first+1
 ts=probe(p,'-select_streams','v:0','-show_entries','frame=pts_time')['frames']
 pts=np.array([float(item['pts_time']) for item in ts])
 assert len(pts)==n and np.all(np.diff(pts)>0),(len(pts),n)
 cerr=np.abs(pts-np.arange(n)/30)
 starts={int(e['first']) for e in rows}
 mapping={f:e['id'] for e in rows for f in range(int(e['first']),int(e['last'])+1)}
 # Full frame luma + motion statistics, not just a keyframe probe.
 cap=cv.VideoCapture(str(p));prev=None;frames=[];similar=[];light=[];black=[];over=[];jumps=[];regular=0;unplanned=[];exact=[]
 for i in range(n):
  ok,x=cap.read();assert ok,(i,'decode')
  y=cv.cvtColor(x,cv.COLOR_BGR2GRAY);f=i+first
  small=cv.resize(y,(320,180),interpolation=cv.INTER_AREA)
  mean,sd=cv.meanStdDev(y);m=float(mean[0][0]);std=float(sd[0][0]);white=cv.countNonZero(cv.threshold(y,249,255,cv.THRESH_BINARY)[1])/y.size
  low=cv.countNonZero(cv.threshold(y,10,255,cv.THRESH_BINARY_INV)[1])/y.size
  expected=f not in starts and source(f-1)==source(f-2)
  ma=float(cv.absdiff(prev,small).mean()) if prev is not None else 0
  if expected:regular+=1
  if m<4 or low>.989:black.append(f)
  if white>.07:over.append(f)
  if f not in starts:
   if ma<.245 and not expected:unplanned.append(f)
   if ma==0 and not expected:exact.append(f)
   if ma>36:jumps.append(f)
   if abs(m-frames[-1]['mean'])>17:light.append(f)
  frames.append(dict(frame=f,id=mapping[f],pts=round(pts[i],6),mean=round(m,3),std=round(std,3),black=round(low,5),white=round(white,5),mad=round(ma,4),cadence=int(expected),cut=int(f in starts)))
  prev=small
 assert not cap.read()[0]
 cap.release();savecsv('QA/Checks/'+tag+'-frames.csv',frames)
 return dict(decoded=n,max_time_error_ms=float(cerr.max()*1000),min_delta=float(np.diff(pts).min()),max_delta=float(np.diff(pts).max()),expected_repeat=regular,unexpected_near=unplanned,unexpected_exact=exact,black_frames=black,bright_area=over,fast_motion=jumps,light_changes=light,min_luma=min(f['mean'] for f in frames),max_luma=max(f['mean'] for f in frames))
def check(p,tag,rows):
 start=time.monotonic()
 meta=probe(p,'-show_format','-show_streams')
 out=dict(file=str(p),sha256=sha(p),ffprobe=meta)
 streams={s['codec_type']:s for s in meta['streams']};v=streams.get('video');a=streams['audio']
 assert a['channels']==2 and int(a['sample_rate'])==48000
 if v:
  if tag=='master':
   assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],v['display_aspect_ratio'],v['r_frame_rate'],v['avg_frame_rate'],float(v['duration']))==(1920,1080,'h264','yuv420p','16:9','30/1','30/1',170)
   assert (a['disposition']['default'],a['codec_name'],a['profile'],float(a['duration']))==(1,'aac','LC',170)
  out['video']=measure_video(p,tag,rows)
  print('VIDEO',tag,out['video'],flush=True)
 out['audio']=measure_audio(p,tag)
 print('AUDIO',tag,out['audio']['samples'],out['audio']['ebu'],out['audio']['channels'],out['audio'].get('offsets'),flush=True)
 out['elapsed']=time.monotonic()-start
 Path('QA/Checks/'+tag+'-audit.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
 return out
if __name__=='__main__':
 r=readcsv('Edit/Cuts.csv')
 if len(sys.argv)>3:r=[e for e in r if e['id'] in sys.argv[3:]]
 check(Path(sys.argv[1]),sys.argv[2],r)
