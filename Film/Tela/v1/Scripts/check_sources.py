"""Recheck native streams, timesteps, interframe changes, cuts and consecutive holds."""
from timeline import *
sys.path.insert(0,str(W/'Scripts/lib'))
import cv2 as cv
import numpy as np, subprocess as sp, hashlib
cv.setNumThreads(1)
def inspect(path):
 name=path.stem
 p=sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)])
 stats=json.loads(p);st={s['codec_type']:s for s in stats['streams']}
 v,a=st['video'],st['audio']
 assert (v['avg_frame_rate'],v['width'],v['height'],v['nb_read_frames'],a['sample_rate'],a['channels'])==('24/1',832,480,'120','32000',2)
 pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=pts_time','-of','json',str(path)]))['frames']
 ts=np.array([float(x['pts_time']) for x in pts])
 assert max(abs(ts-np.arange(120)/24))<.000002
 src=cv.VideoCapture(str(path))
 small=[];means=[];dark=[];mads=[];flows=[];whole=[];prev=None
 while True:
  ok,x=src.read()
  if not ok:break
  y=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
  reduced=cv.resize(y,(208,120),interpolation=cv.INTER_AREA)
  means.append(round(float(y.mean()),3));dark.append(round(float((y<8).mean()),4))
  if prev is not None:
   mads.append(round(float(cv.absdiff(prev,y).mean()),5))
   if len(small)%4==0:
    mv=cv.calcOpticalFlowFarneback(small[-4],reduced,None,.5,3,13,2,5,1.1,0)
    flows.append([len(small)+1,*np.percentile(np.linalg.norm(mv,axis=2),[50,95]).round(3).tolist()])
  prev=y;small.append(reduced);whole.append(hashlib.sha1(y).hexdigest())
 src.release()
 assert len(small)==120
 def where(x):return (np.where(x)[0]+2).tolist()
 out=dict(streams=st,first_pts=ts[0],last_pts=ts[-1],max_ptserr=float(max(abs(ts-np.arange(120)/24))),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),luma=means,black=dark,deltas=mads,flow_4f=flows,unique=len(set(whole)),identical=where(np.array(mads)==0),low=where(np.array(mads)<.14),jumps=where(np.array(mads)>max(14,np.median(mads)*6)))
 (W/'QA/Checks'/(name+'.json')).write_text(json.dumps(out,indent=1))
 print(name,'luma',min(means),max(means),'diff',np.percentile(mads,[0,50,100]).round(2),'same',out['identical'][:10],'near',len(out['low']),'jumps',out['jumps'][:14])
 return out
if __name__=='__main__':
 if len(sys.argv)>1:files=list(map(Path,sys.argv[1:]))
 else:files=[W/d['file'] for d in index().values()]
 for p in files:
  if not (W/'QA/Checks'/(p.stem+'.json')).is_file():inspect(p)
