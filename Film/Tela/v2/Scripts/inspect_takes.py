"""Verify raw 24p timing, audit all decoded frames, inspect neighboring handles, record offline selects."""
from prep import *
import argparse,subprocess as sp,numpy as np,os,time
sys.path.insert(0,str(W/'Scripts/deps'))
import cv2
cv2.setNumThreads(2)
def readframes(p,scale=1):
 cap=cv2.VideoCapture(str(p));out=[]
 try:
  while True:
   ok,x=cap.read()
   if not ok:break
   if scale>1:x=cv2.resize(x,(832//scale,480//scale),interpolation=cv2.INTER_AREA)
   out.append(x)
 finally:cap.release()
 return np.array(out)
def probe(p):
 data=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-show_frames','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,duration,sample_rate,channels:frame=media_type,best_effort_timestamp_time','-print_format','json',str(p)]))
 v,a=data['streams'];ts=np.array([float(x['best_effort_timestamp_time']) for x in data['frames'] if x['media_type']=='video'])
 assert (v['width'],v['height'],v['avg_frame_rate'],len(ts),int(v['nb_frames']))==(832,480,'24/1',120,120)
 assert (a['sample_rate'],a['channels'])==('32000',2) and abs(float(a['duration'])-5)<.05
 assert np.max(np.abs(ts-np.arange(120)/24))<.0001
 return [v,a]
def small(x):return cv2.resize(x,(208,120),interpolation=cv2.INTER_AREA)
def thumb(x):return cv2.resize(x,(320,184),interpolation=cv2.INTER_AREA)
def collect(shots=None):
 takes=[]
 for p in sorted((Q/'Batches').glob('S*-v??.json')):
  info=json.loads(p.read_text());s=info['shot']
  if shots and s not in shots:continue
  j=W/info['run'];mm=json.loads(j.read_text())
  for n,c in enumerate(mm['clips']):
   src=j.parent/c['file'];clipid=f"{s}v{info['revision']:02d}_{n+1}"
   takes.append(dict(id=clipid,shot=s,seed=c['seed'],raw=str(src.relative_to(W)),six=str((j.parent/c['sheet']).relative_to(W)),run=info['run'],request=c['request_s'],startup=info['start_s'],trim=c['trim_s'],cached=c['metrics'].get('cache_hit')))
 return takes
def review(takes):
 (Q/'Takes').mkdir(exist_ok=True)
 reports=[]
 for r in takes:
  p=W/r['raw'];o=Q/'Takes'/(r['id']+'.json')
  if o.exists():reports.append(json.loads(o.read_text()));continue
  probe(p);a=readframes(p)
  assert a.shape==(120,480,832,3)
  grey=np.array([cv2.cvtColor(small(x),cv2.COLOR_BGR2GRAY) for x in a])
  luma=grey.mean(axis=(1,2));diff=np.abs(np.diff(grey.astype('f'),axis=0)).mean((1,2))
  repeated=[k for k in range(1,120) if np.array_equal(a[k-1],a[k])]
  motion=[];response=[]
  h=cv2.createHanningWindow((208,120),cv2.CV_32F)
  for j in range(1,120):
   shift,res=cv2.phaseCorrelate(grey[j-1].astype('f'),grey[j].astype('f'),h)
   motion.append(float(np.linalg.norm(shift))*4);response.append(res)
  info={**r,'duplicate':repeated,'black':np.where(luma<3)[0].tolist(),'light_jump':(np.where(abs(np.diff(luma))>18)[0]+1).tolist(),'cuts':(np.where(diff>max(26,8*np.median(diff)))[0]+1).tolist(),'median_change':round(float(np.median(diff)),3),'max_change':round(float(max(diff)),3),'frame_min':round(float(luma.min()),3),'pan95':round(float(np.quantile(motion,.95)),2)}
  o.write_text(json.dumps(info,indent=2));reports.append(info)
  np.savetxt(o.with_suffix('.csv'),np.stack([np.arange(1,120),luma[1:],diff,motion,response],1),delimiter=',',fmt='%.5f',header='frame0,luma,diff,movement,phase_response')
  del a
 if reports:write(Q/'CandidateStats.csv',[json.loads(p.read_text()) for p in sorted((Q/'Takes').glob('S*.json'))])
 print('verified takes',len(reports),'anomalies',[(r['id'],r['duplicate'],r['black'],r['light_jump'],r['cuts']) for r in reports if r['duplicate'] or r['black'] or r['light_jump'] or r['cuts']])
def sheets(takes,group=4):
 for n in range(0,len(takes),group):
  sub=takes[n:n+group];mats=[]
  for r in sub:
   a=cv2.imread(str(W/r['six']));assert a is not None
   a=cv2.resize(a,(696,267),interpolation=cv2.INTER_AREA)
   cv2.putText(a,r['id'],(5,16),0,.45,(0,0,0),3,cv2.LINE_AA)
   cv2.putText(a,r['id'],(5,16),0,.45,(255,255,255),1,cv2.LINE_AA);mats.append(a)
  out=Q/'Takes'/(sub[0]['id']+'--'+sub[-1]['id']+'.jpg')
  cv2.imwrite(str(out),np.vstack(mats),[cv2.IMWRITE_JPEG_QUALITY,93]);print(out.name)
def cut(choices):
 rws=rows(E/'Cuts.csv');all_takes={r['id']:r for r in collect()}
 for r in rws:
  if r['shot'] not in choices:continue
  k,inu,why,*rest=choices[r['shot']];t=all_takes[k];assert t['shot']==r['shot']
  st=int(r['in_src']) if inu is None else int(inu);end=st+int(r['out24'])-int(r['in24'])
  assert st>=0 and end<=120
  r.update(in_src=st,out_src=end,raw=t['raw'],seed=t['seed'],run=t['run'],decision=why)
  if rest:r.update(rest[0])
 write(E/'Cuts.csv',rws)
 ledger=[]
 for t in all_takes.values():
  r=next(v for v in rws if v['shot']==t['shot'])
  if not r['raw']:continue
  ledger.append({**t,'chosen':t['raw']==r['raw'],'notes':r['decision']})
 if ledger:write(E/'Selections.csv',ledger)
def delta(a,b):return np.mean(cv2.absdiff(a,b))
def seam(x,y):
 a=readframes(W/x['raw'],4);b=readframes(W/y['raw'],4)
 leftdur=int(x['out24'])-int(x['in24']);rightdur=int(y['out24'])-int(y['in24'])
 def compare(i,j):
  end=a[i-1].astype('f');nxt=b[j].astype('f')
  ch=delta(end,nxt)
  motion=delta(end-a[i-2].astype('f'),b[j+1].astype('f')-nxt)
  return float(ch+.35*motion),i,j
 opt=sorted([compare(i,j) for i in range(leftdur,121) for j in range(0,121-rightdur)])
 i,j=int(x['out_src']),int(y['in_src']);now=compare(i,j)
 print(x['shot'],y['shot'],'current score/out/in',now,'closest',opt[:4])
 return opt[:5]
def seams():
 result=[];rws=rows(E/'Cuts.csv');(Q/'Seams').mkdir(exist_ok=True)
 prev=None
 for idx,r in enumerate(rws):
  if not r['raw']:prev=None;continue
  arr=readframes(W/r['raw'],2);head,tail=int(r['in_src']),int(r['out_src'])
  if prev is not None:
   a=rws[idx-1];both=np.concatenate((prev,arr[head:head+12]))
   assert len(both)==24
   sheet=np.vstack([np.hstack([small(y) for y in both[i:i+6]]) for i in range(0,24,6)])
   cv2.imwrite(str(Q/'Seams'/(a['shot']+'-'+r['shot']+'.jpg')),sheet,[cv2.IMWRITE_JPEG_QUALITY,93])
   stats=[delta(both[i],both[i+1]) for i in range(23)]
   smooth=r['transition'].startswith('连续')
   result.append(dict(at=r['start'],pair=a['shot']+'-'+r['shot'],same_shot=smooth,boundary=round(stats[11],3),motion_before=round(np.median(stats[:11]),3),motion_after=round(np.median(stats[12:]),3),candidates=str(seam(a,r)) if smooth else ''))
  prev=arr[tail-12:tail].copy()
 if result:write(Q/'Seams.csv',result)
if __name__=='__main__':
 op=sys.argv[1]
 if op=='check':
  t=collect(sys.argv[2:]);review(t);sheets(t)
 elif op=='choose':cut(json.loads(Path(sys.argv[2]).read_text()))
 elif op=='seams':seams()
