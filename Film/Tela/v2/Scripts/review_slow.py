"""Inspect the lowest movement flagged per shot, excluding standard FPS conversions."""
from inspect_takes import *
from itertools import groupby
import av
def examine(label,path,rate):
 data=json.loads((Q/(label+'-timing.json')).read_text())
 stats=np.loadtxt(Q/(label+'-motion.csv'),delimiter=',')
 flagged=set(data['slow_0_2_nonregular'])
 cuts=rows(E/'Cuts.csv')
 timeline=[]
 frames=set()
 for r in cuts:
  lo,hi=(int(r['in24']),int(r['out24'])) if rate==24 else (int(r['first30'])-1,int(r['last30']))
  indices=[n for n in range(lo,hi) if n in flagged]
  if not indices:continue
  x=min(indices,key=lambda n:stats[n,3])
  a,b=max(x-8,lo),min(x+8,hi-1)
  consecutive=max(len(list(g)) for yes,g in groupby(n in flagged for n in range(lo,hi) if not stats[n,-1]) if yes)
  timeline.append(dict(shot=r['shot'],count=len(indices),longest_native=consecutive,frame0=x,seconds=round(x/rate,4),delta=stats[x,3],start=a,end=b))
  frames.update([a,x-1,x,b])
 assert sum(r['count'] for r in timeline)==len(flagged)
 fil=av.open(str(W/path));v=fil.streams.video[0];v.thread_type='AUTO';v.codec_context.thread_count=3
 pics={i:f.to_ndarray(format='bgr24') for i,f in enumerate(fil.decode(v)) if i in frames};fil.close()
 for j in range(0,len(timeline),6):
  strips=[]
  for row in timeline[j:j+6]:
   k=row['frame0'];a,b=row['start'],row['end']
   patch=cv2.absdiff(pics[k],pics[k-1])
   row['peak_RGB_step']=int(patch.max());row['moving_pixels']=int(np.any(patch,axis=2).sum())
   assert row['moving_pixels']>0
   frames=[pics[a],pics[k-1],pics[k],pics[b],cv2.convertScaleAbs(patch,alpha=15)]
   mini=[cv2.resize(item,(240,135),interpolation=cv2.INTER_AREA) for item in frames];strip=np.hstack(mini)
   for thickness,color in [(3,(0,0,0)),(1,(254,254,254))]:cv2.putText(strip,'%s %.2fs'%(row['shot'],row['seconds']),(4,14),0,.41,color,thickness,cv2.LINE_AA)
   strips.append(strip)
  cv2.imwrite(str(Q/(label+'-quiet-%02d.jpg'%(j//6+1))),np.vstack(strips))
 print(label,len(flagged),len(timeline),max((r['longest_native'] for r in timeline),default=0))
 if timeline:write(Q/(label+'-quiet.csv'),timeline)
if __name__=='__main__':
 for filename in sys.argv[1:]:
  examine(Path(filename).stem,filename,24 if filename.startswith(('Edit/','QA/')) else 30)
