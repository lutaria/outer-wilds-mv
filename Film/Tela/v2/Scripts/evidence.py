"""Read-only measurements of full motion and stream timing, marks for manual review."""
from inspect_takes import *
import av,hashlib,math
from fractions import Fraction
def check(path,rate,w,h,expected):
 src=W/path;a=av.open(str(src));v=a.streams.video[0];v.thread_type='AUTO';v.codec_context.thread_count=3
 test=sp.check_output(['ffprobe','-loglevel','error','-show_streams','-show_format','-print_format','json',str(src)])
 meta=json.loads(test)
 base=Q/src.stem
 (Q/(src.stem+'-probe.json')).write_bytes(test)
 assert (v.width,v.height)==(w,h) and v.average_rate==rate
 assert len(a.streams.video)==1
 if rate==30:
  stream=meta['streams'][1];assert stream['disposition']['default']==1 and stream['channels']==2
  assert stream['codec_name']=='pcm_s16le' if src.suffix=='.mov' else (stream['codec_name']=='aac' and stream['profile']=='LC')
  assert abs(float(stream['start_time']))<.001 and abs(float(stream['duration'])-280)<.025
 ts=[];luma=[];change=[];exact=[];edges=[];flash=[];motion=[];prev=None;lastsig=None
 for i,f in enumerate(a.decode(v)):
  t=float(f.time);ts.append(t)
  g=f.to_ndarray(format='gray')
  sig=hashlib.blake2s(g,digest_size=8).hexdigest()
  if sig==lastsig:exact.append(i)
  lastsig=sig
  sm=cv2.resize(g,(224,126),interpolation=cv2.INTER_AREA);luma.append(float(sm.mean()))
  diff=0 if prev is None else cv2.absdiff(sm,prev)
  change.append(0 if i==0 else float(diff.mean()))
  if i and change[-1]>.12:motion.append(int(i))
  if i and abs(luma[-1]-luma[-2])>22:flash.append(i)
  if i and change[-1]>28:edges.append(i)
  prev=sm
 a.close()
 assert len(ts)==expected
 delta=np.abs(np.array(ts)-np.arange(expected)/rate)
 assert np.max(delta)<.0006
 actualcuts=[int(r['first30'])-1 if rate==30 else int(r['in24']) for r in rows(E/'Cuts.csv')]
 def outside(nums,n=1):return [i for i in nums if min(abs(c-i) for c in actualcuts)>n]
 n=np.arange(expected)
 # The FPS filter rounds consecutive input timestamps to whole output ticks.
 regular=[int(x) for x in (np.nonzero(np.diff(np.rint(np.arange(0,6721)*1.25+1e-8).astype('i'))==2)[0]*1.25+.50001).astype('i')+1] if rate==30 else []
 natural=set(np.flatnonzero(np.diff(np.floor(np.arange(6721)*1.25+.5).astype(int))==2).tolist())
 cadence=set([math.floor(k*1.25+.5)+1 for k in natural]) if rate==30 else set()
 slow=set(np.where(np.array(change)<.20)[0].tolist())-{0}
 # Periodic repeats may not be pixel-identical after H.264 compression.
 modstats={str(x):round(float(np.median(np.asarray(change)[x::5])),4) for x in range(5)}
 result=dict(name=path,frames=expected,fps=rate,first=ts[0],last=ts[-1],largest_pts_error=float(max(delta)),min_luma=min(luma),max_luma=max(luma),black=[i for i,x in enumerate(luma) if x<2.5],exact=len(exact),expected_repeats=len(cadence),noncadence_exact=sorted(set(exact)-cadence),slow_0_2_nonregular=sorted(slow-cadence),noncut_brightness=outside(flash),noncut_change=outside(edges),five_frame_median=modstats)
 (Q/(src.stem+'-timing.json')).write_text(json.dumps(result,indent=2))
 np.savetxt(str(base)+'-motion.csv',np.array([n,ts,luma,change,[int(i in cadence) for i in n]]).T,fmt=['%d','%.8f','%.4f','%.5f','%d'],delimiter=',',header='frame0,time,luma,delta,cadence')
 print(src.name,'delta range',round(max(delta),7),'frames',len(ts),'dark',result['black'][:20],'dup',len(exact),'dup out of cadence',result['noncadence_exact'][:25],'flash',result['noncut_brightness'][:30],'abrupt',result['noncut_change'][:30],'5 medians',modstats,flush=True)
if __name__=='__main__':
 for path in sys.argv[1:]:
  if path.endswith('Master24.mkv'):check(path,24,832,468,6720)
  elif path.endswith('Motion-review.mp4'):check(path,24,1280,720,6720)
  else:check(path,30,1920,1080,8400)
