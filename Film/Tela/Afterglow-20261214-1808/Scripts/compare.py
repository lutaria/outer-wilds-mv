"""Match both decoded picture streams by frame number and test coordinate winding and reading direction."""
from delivery_check import *
from picture import glyphs,screens
def coordinates():
 path=Path('Output/After-the-Signal.mp4')
 cap=cv.VideoCapture(str(path))
 result={}
 # Inspect a settled frame and compare all illuminated polylines to the original control points.
 for name,frame in [('L1',2565),('V1',3603),('V4',3992)]:
  row=next(e for e in readcsv('Edit/Cuts.csv') if e['id']==name)
  first=int(row['first'])
  assert first<=frame<=int(row['last'])
  f=int(row['src_first'])+source(frame-1)-source(first-1)
  info=screens[name];keys=info['keys']
  pts=np.array([line[1:] for line in keys])
  corner=np.float32([np.interp(f,[k[0] for k in keys],v) for v in pts.T]).reshape(4,2)
  dst=np.float32([[0,0],[375,0],[375,150],[0,150]])
  area=cv.contourArea(corner,oriented=True)
  assert area>0
  cap.set(cv.CAP_PROP_POS_FRAMES,frame-1)
  ok,img=cap.read();assert ok
  panel=cv.warpPerspective(img,cv.getPerspectiveTransform(corner,dst),(375,150))
  cv.imwrite('QA/Checks/'+name+'-rectified.png',panel)
  y=cv.cvtColor(panel,cv.COLOR_BGR2GRAY)
  result[name]=dict(frame=frame,area=area,order=info['on'],lines=[])
  for points in glyphs():
   marks=np.zeros_like(y)
   cv.polylines(marks,[np.int32(np.round(points))],False,255,2)
   vals=y[marks>0]
   result[name]['lines'].append(dict(vertices=len(points),fraction_above_160=round(float((vals>160).mean()),6),median=float(np.median(vals))))
  print(name,result[name],flush=True)
 cap.release()
 Path('QA/Checks/coordinate-check.json').write_text(json.dumps(result,indent=2))
def compare():
 m=Path('Output/After-the-Signal.mp4');w=m.with_suffix('.webm')
 # The Opus pre-skip and the Matroska millisecond time base do not change which encoded pictures correspond.
 filters='[0:v]settb=1/30,setpts=N[orig];[1:v]settb=1/30,setpts=N[alt];[orig][alt]ssim=stats_file=QA/Checks/compare-frames.txt'
 p=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-threads','4','-i',str(m),'-threads','4','-i',str(w),'-filter_complex',filters,'-an','-f','null','-'],stderr=sp.PIPE,text=True,check=True)
 Path('QA/Logs/compare.txt').write_text(p.stderr)
 q=Path('QA/Checks/compare-frames.txt').read_text().splitlines()
 assert len(q)==5100
 score=np.array([float(re.search(r'All:([0-9.]+)',s)[1]) for s in q])
 out=dict(aligned_frames=len(q),ssim_mean=float(score.mean()),min=float(score.min()),min_frame=int(np.argmin(score)+1),percentile_1=float(np.percentile(score,1)))
 print(out,flush=True)
 Path('QA/Checks/compare.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':coordinates();compare()
