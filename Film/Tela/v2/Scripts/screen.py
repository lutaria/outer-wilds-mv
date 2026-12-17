"""Extract review frames directly from each inspected export, in presentation order."""
from inspect_takes import *
import av
from fractions import Fraction
def montage(path):
 video=av.open(str(W/path));v=video.streams.video[0]
 v.thread_type='AUTO';v.codec_context.thread_count=3
 rate=next(n for n in (24,30) if v.average_rate==n)
 folder=Q/('Frames-'+Path(path).stem);folder.mkdir(exist_ok=True)
 wants={};keys=[]
 for r in rows(E/'Cuts.csv'):
  i,j=(int(r['first30'])-1,int(r['last30'])) if rate==30 else (int(r['in24']),int(r['out24']))
  for n in [i+2,i+(j-i)//3,j-(j-i)//3,j-3]:
   wants[n]=r['shot']
 times=[.95,23.05,31.8,39.42,39.93,40.39,43.9,75.16,77.7,81.61,85.96,88.3,94.4,97.54,101.6,105.2,108,115.3,116.7,123.1,134.35,136.55,147,150,158.99,159.5,161.8,165.3,168.7,172,176.1,180,183.7,185.1,188.32,191,197.86,201.5,202.95,204.62,206.17,209,215.1,220.5,222.9,226,229,233,235,237.3,241,248.5,253,255.96,256.04,259,265.65,267,270.38,274.14,277.3,279.94]
 singles={round(t*rate):t for t in times};grid=[]
 for i,frame in enumerate(video.decode(v)):
  if i not in wants and i not in singles:continue
  bgr=frame.to_ndarray(format='bgr24')
  if i in singles:
   cv2.imwrite(str(folder/('%06.2f.jpg'%singles[i])),bgr,[cv2.IMWRITE_JPEG_QUALITY,98])
  if i in wants:
   keys.append(dict(shot=wants[i],frame0=i,pts=float(frame.time)))
   tile=cv2.resize(bgr,(240,135),interpolation=cv2.INTER_AREA)
   label=f"{wants[i]}  {float(frame.time):06.2f}"
   for color,thickness in [((0,0,0),3),((243,244,245),1)]:cv2.putText(tile,label,(3,11),0,.33,color,thickness,cv2.LINE_AA)
   grid.append(tile)
   if len(grid)==20:
    sheet=np.vstack([np.hstack(grid[j:j+4]) for j in range(0,20,4)])
    cv2.imwrite(str(folder/(wants[i]+'.jpg')),sheet,[cv2.IMWRITE_JPEG_QUALITY,94]);grid=[]
 video.close();assert len(keys)==320 and not grid;write(folder/'Samples.csv',keys)
 print(folder,len(keys),len(singles))
if __name__=='__main__':
 for file in sys.argv[1:]:montage(file)
