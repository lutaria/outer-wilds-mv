from inspect_takes import *
from playwright.sync_api import sync_playwright
import math
left,i,right,j=sys.argv[1:];i=int(i);j=int(j)
idx={t['id']:t for t in collect()};dur={r['shot']:int(r['out24'])-int(r['in24']) for r in rows(E/'Cuts.csv')}
a=readframes(W/idx[left]['raw'])[i:i+dur[left[:3]]];b=readframes(W/idx[right]['raw'])[j:j+dur[right[:3]]]
stem=Q/'Seams'/(left+'-'+right)
frames=np.concatenate([a,b])
cv2.imwrite(str(stem)+'-edges.jpg',np.vstack([a[-1],b[0]]),[cv2.IMWRITE_JPEG_QUALITY,97])
with open(str(stem)+'-flow.csv','w') as f:
 print('src_delta,mae,mean_u,mean_v,p90_d,p99_d',file=f)
 for k in range(len(a)-11,len(a)+12):
  aa,bb=frames[k-1:k+1]
  x,y=(cv2.cvtColor(z,cv2.COLOR_BGR2GRAY) for z in (aa,bb))
  flow=cv2.calcOpticalFlowFarneback(x,y,None,.5,3,21,3,5,1.1,0)
  mag=np.linalg.norm(flow,axis=2)
  print(k-len(a),round(delta(aa,bb),3),*np.round(flow.mean((0,1)),3),*np.round(np.quantile(mag,[.90,.99]),3),sep=',',file=f)
out=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','832x480','-r','24','-i','-','-ss',str(int(next(r for r in rows(E/'Cuts.csv') if r['shot']==left[:3])['in24'])/24),'-i',str(W/'Audio/Mix.wav'),'-t',str(len(frames)/24),'-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-c:a','aac',str(stem)+'.mp4'],stdin=sp.PIPE)
out.communicate(frames.tobytes());assert out.returncode==0
print(stem,len(frames))
