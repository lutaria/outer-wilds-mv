"""Private timing check only. Nearest key over the locked score. Never an input to the edit."""
from prep import *
import subprocess
keys=rows(E/'Keyframes.csv');cuts=rows(E/'Assembly.csv')
with (Q/'Timing.ffconcat').open('w') as f:
 print('ffconcat version 1.0',file=f)
 for r in cuts:
  n=int(r['out24'])-int(r['in24'])
  for k,frames in zip(['k1','k2'],[n//2,n-n//2]):
   print("file '../Keyframes/%s.png'"%r[k],file=f)
   print('option framerate 24',file=f);print('duration %.10f'%(frames/24),file=f)
 print("file '../Keyframes/K155.png'",file=f);print('option framerate 24',file=f)
# Encode exactly N frames per pose, never quantize per-pose intervals via the demuxer.
sys.path.insert(0,str(W/'Scripts/deps'))
import cv2
cv2.setNumThreads(1)
p=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-s','832x468','-r','24','-i','-','-i',str(W/'Audio/Score.wav'),'-map','0:v:0','-map','1:a:0','-t','280','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',str(Q/'Timing-only.mp4')],stdin=subprocess.PIPE)
for r in cuts:
 n=int(r['out24'])-int(r['in24'])
 for k,frames in zip(['k1','k2'],[n//2,n-n//2]):
  img=cv2.imread(str(K/(r[k]+'.png')))
  b=cv2.resize(img,(832,468),interpolation=cv2.INTER_AREA).tobytes()
  for _ in range(frames):p.stdin.write(b)
p.stdin.close()
if p.wait():raise SystemExit('encoding failed')
