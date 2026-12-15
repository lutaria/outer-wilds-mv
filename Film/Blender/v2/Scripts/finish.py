"""Display-referred optical finish. No temporal interpolation. Previs and final use identical cuts."""
import sys,os,math,time,json,functools,subprocess,concurrent.futures,itertools,collections
from pathlib import Path
sys.path.insert(0,'Scripts/lib')
import numpy as np,cv2
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from cut import shots,F
cv2.setNumThreads(1)
font='/home/kurisu/.local/share/fonts/NotoSansSC-Regular.otf'
serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
cards=[
 (0,4,'信 号 抵 达 之 后','非官方同人作品   /   含本篇及 DLC 剧透','title'),
 (20.08,23.32,'预  示','万物的终点','small'),
 (29.57,32.42,'梦  境','','small'),
 (64.2,67.58,'黑  棘','','small'),
 (75.16,78.66,'碎空星    ·    余烬双星','','small'),
 (86.13,88.9,'灰烬双星计划','','small'),
 (89.19,92.46,'太阳站     /     点火失败','','small'),
 (92.72,95.43,'闯入者     /     冰核','','small'),
 (95.51,98.36,'幽灵物质','','small'),
 (102,105.48,'约二十八万年后','太阳寿命的终点','small'),
 (111.08,117.9,'探测次数','','count'),
 (127.63,130.87,'量子卫星     /     第六个位置','','small'),
 (134.88,138.84,'如果有意识的观察者进入宇宙之眼呢？','','question'),
 (139.06,141.82,'梦  境','','small'),
 (187.04,189.97,'深巨星     /     追踪模块','','small'),
 (218.13,221,'记忆里','','small'),
 (270.62,274.52,'信 号 抵 达 之 后','OUTER WILDS    /    ECHOES OF THE EYE','end'),
 (274.52,277.98,'Mobius Digital    •    Andrew Prahlow','钢琴翻奏与 MIDI    MikoWorks     /     youtube.com/@miko-works','credit')]
# The image is coded on the full raster. Subtitles and credits stay inside a 5% safe area.
@functools.lru_cache(maxsize=24)
def label(w,l1,l2,style):
 H=1080;W=1920;can=Image.new('RGBA',(W,H));d=ImageDraw.Draw(can);ivory=(255,241,213,255);green=(163,234,205,255)
 def text(x,y,string,size,color=ivory,ft=font,anchor='lm'):
  d.text((x,y),string,font=ImageFont.truetype(ft,size),fill=color,anchor=anchor,stroke_width=1,stroke_fill=(16,19,31,70))
 if style=='title':
  text(1800,444,l1,78,ivory,font,'rm');d.line((1222,527,1794,527),fill=green,width=2);text(1798,579,l2,30,green,font,'rm')
 elif style in ['end','credit']:
  if style=='end':text(960,829,l1,68,ivory,font,'mm');text(960,915,l2,26,green,mono,'mm')
  else:
   for x,role,who in [(699,'原    作','Mobius Digital'),(1221,'原作音乐','Andrew Prahlow')]:
    text(x,784,role,29,green,font,'mm')
    text(x,851,who,48,ivory,serif,'mm')
   text(960,944,l2,33,ivory,font,'mm')
 elif style=='question':text(960,968,l1,42,ivory,font,'mm')
 elif style=='count':
  text(117,844,l1,33,green);text(113,917,l2,58,ivory,mono)
 else:
  d.line((116,893,116,948),fill=green,width=3);text(144,916,l1,44)
  if l2:text(147,972,l2,29,green)
 bbox=can.getbbox();x0,y0,x1,y1=bbox;can=can.crop((x0-13,y0-13,x1+13,y1+13))
 if w!=1920:can=can.resize((max(1,round(can.width*w/W)),max(1,round(can.height*w/W))),Image.Resampling.LANCZOS)
 a=np.asarray(can);return round((x0-13)*w/W),round((y0-13)*w/W),a[:,:,2::-1].astype('f'),a[:,:,3:4].astype('f')/255
@functools.lru_cache(maxsize=4)
def vignette(w):
 h=w*9//16;y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
 v=(1-.154*(x*x+.91*y*y)**1.39).clip(.6,1).astype('f')
 return cv2.merge([v,v,v])
@functools.lru_cache(maxsize=40)
def grade(n):
 ch=shots[n]['ch']
 tint={1:(1.02,1.015,.99),2:(1.04,1.013,.925),3:(1.05,1.01,1.014),4:(1.025,1,1.03),5:(.988,1.02,1.029),6:(1.064,1,1.006),7:(1.025,1.022,.996),8:(1.061,.995,1.02),9:(1.009,1.012,1.052)}[ch]
 if n=='ruin':tint=(1.225,1.044,.79)
 p=np.arange(256)/255
 base=(.993*p**.944+.026*np.sin(p*math.pi))
 if n in ['outage','wreck','whistle','ice']:base=p**.88
 return np.clip(np.stack([(base*tint[i]+[.014,.008,.006][i]*(1-p)**3)*255 for i in range(3)],1).reshape(256,1,3),0,255).astype('uint8')
def blend(frame,t,style):
 h,w=frame.shape[:2]
 for a,b,l1,l2,cls in cards:
  if a<=t<b:
   alpha=min(1,(t-a)*3.4,(b-t)*3.4)
   if cls=='count':
    if t<115.25:l2=f'{int(9318054*(1-((115.3-t)/4.22)**2)):,}'
    else:l2='9,318,054'
   xx,yy,col,mask=label(w,l1,l2,cls)
   if cls=='title':
    r=frame[:,int(w*.46):];fac=np.linspace(1,1-.59*alpha,r.shape[1],dtype='f');r[:]=np.round(r*fac[None,:,None])
   elif cls in ['credit','end']:
    top=round(h*.525);r=frame[top:]
    # Separate the light filaments from lettering without cutting the picture.
    k=np.linspace(0,1,len(r),dtype='f');q=np.minimum(1,k/.495)
    fac=1-(.801*q*q*(3-2*q)+.09*k)*min(1,(t-270.62)*3.4,(277.98-t)*3.4)
    r[:]=np.round(r*fac[:,None,None])
   else:
    top=round(h*.64);r=frame[top:];fac=np.linspace(1,1-.62*alpha,len(r),dtype='f')
    r[:]=np.round(r*fac[:,None,None])
   g=frame[yy:yy+len(mask),xx:xx+mask.shape[1]]
   g[:]=(g*(1-mask*alpha)+col*mask*alpha).astype('uint8')
 return frame
def process(im,n,j):
 m=shots[n];w=im.shape[1];h=im.shape[0];t=(m['start']+j-2)/30;u=(j-1)/(m['n']-1)
 im=cv2.LUT(im,grade(n))
 # Two sizes of lens scatter sampled from highlights, then a print vignette.
 lo=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA)
 bright=cv2.subtract(lo,(157,157,157,0))
 glow=cv2.GaussianBlur(bright,(0,0),max(1,w*.0019))
 wide=cv2.resize(bright,(w//16,h//16),interpolation=cv2.INTER_AREA);wide=cv2.GaussianBlur(wide,(0,0),max(1,w*.002))
 glow=cv2.addWeighted(glow,.41,cv2.resize(wide,(w//4,h//4)),.56,0)
 if 159<=t<170:
  # The same present-day objects, now seen through the Prisoner's light.
  im=cv2.addWeighted(im,.69,cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.31,0)
  im=cv2.add(im,(11,16,1,0));glow=cv2.convertScaleAbs(glow,alpha=1.31)
 if n=='ruin':im=cv2.addWeighted(im,.43,cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.57,0)
 im=cv2.add(im,cv2.resize(glow,(w,h)))
 im=cv2.multiply(im,vignette(w),dtype=cv2.CV_8U)
 # Match flashes restricted to the source of each cut.
 for at,l,col,amount in [(20,.17,(194,229,213),.35),(29.5,.38,(149,220,164),.48),(42,.19,(168,247,210),.44),(61.5,.22,(181,229,255),.58),(64,.18,(211,236,255),.47),(95.5,.16,(189,241,181),.67),(96.99,.38,(173,255,195),.43),(105.5,.38,(255,237,193),.83),(118,.21,(152,233,255),.32),(139,.25,(136,197,147),.52),(142,.33,(154,254,172),.49),(159,.38,(163,232,200),.6),(170,.27,(171,228,249),.48),(209,.41,(255,237,223),.81),(218,.43,(250,190,152),.52),(270,.58,(237,249,255),.94)]:
  if abs(t-at)<l:
   v=(1-abs(t-at)/l)**1.6*amount;im=cv2.addWeighted(im,1-v,im,0,0);im=cv2.add(im,(*[float(x*v)for x in col],0));break
 if t<.52 or t>277.1:
  k=max(.14,min(1,.14+t/.52,.14+(278-t)/.9));im=cv2.convertScaleAbs(im,alpha=k)
 return blend(im,t,n)
def one(job):
 mode,n,j=job;src=Path(f'Renders/{mode}/{n}/{j:04}.jpg');im=cv2.imread(str(src))
 if im is None or im.shape[:2]!=((270,480)if mode=='pre' else (1080,1920)):raise RuntimeError(str(src))
 im=process(im,n,j)
 if mode=='pre':return im
 out=Path('Renders/grade')/n;out.mkdir(exist_ok=True,parents=True)
 ok=cv2.imwrite(str(out/f'{j:04}.jpg'),im,[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
 if not ok:raise ValueError(n)
 return j
def main(mode,names):
 t0=time.time()
 if mode=='pre':
  p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','480x270','-r','30','-i','-','-i','Audio/Answer.wav','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-disposition:a','default','-movflags','+faststart','QA/Previs.mp4'],stdin=subprocess.PIPE)
 with concurrent.futures.ThreadPoolExecutor(max_workers=5)as ex:
  for n in names:
   count=shots[n]['n'];assert len(list(Path(f'Renders/{mode}/{n}').glob('*.jpg')))==count,n
   for i in range(1,count+1,18):
    for x in ex.map(one,[(mode,n,j)for j in range(i,min(count+1,i+18))]):
     if mode=='pre':p.stdin.write(memoryview(x))
   print(n,count,round(time.time()-t0,2),flush=True)
 if mode=='pre':
  p.stdin.close();assert p.wait()==0
if __name__=='__main__':main(sys.argv[1],sys.argv[2:]or list(shots))
