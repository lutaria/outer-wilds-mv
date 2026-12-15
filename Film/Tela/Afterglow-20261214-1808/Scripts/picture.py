"""Conform selected H3 shots using their original time base. No motion synthesis."""
from timeline import *
import argparse,subprocess as sp, time,functools,math,re,hashlib
sys.path.insert(0,str(W/'Scripts/lib'))
import cv2 as cv, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv.setNumThreads(3)
grade=json.load(open('Edit/Grade.json'))
titles=json.load(open('Edit/Titles.json'))
screens=json.load(open('Edit/Screens.json'))
font=lambda name:sp.check_output(['fc-match',name,'-f','%{file}'],text=True)
SC=font('Noto Sans SC');SERIF=font('DejaVu Serif')
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
@functools.lru_cache(maxsize=12)
def tone_map(style):
 p=grade[style]
 t=np.clip((np.arange(256)-p['black'])/255,0,1)[:,None]
 # lift only the toe, shoulder rolls off before clipping.
 l=(t**(1/p['gamma']))*255*p['gain']*np.array(p['highlights'])[::-1]+np.array(p['shadows'])[::-1]*(1-t)**2
 if style!='neutral':
  l=np.where(l>223,223+32*np.tanh((l-223)/32),l)
 return np.clip(np.rint(l),0,255).astype('uint8').reshape(1,256,3)
def base(pic,style,fit):
 if fit=='crop':pic=pic[6:474]
 elif fit=='left':pic=pic[18:441,:752]
 elif fit=='sky':pic=pic[15:465,32:832]
 elif fit=='escort':pic=pic[76:436,96:736]
 elif fit=='core':pic=pic[115:448,120:712]
 elif fit!='fit':raise ValueError(fit)
 pic=cv.LUT(pic,tone_map(style))
 sat=grade[style]['saturation']
 if sat!=1:pic=cv.addWeighted(pic,sat,cv.cvtColor(cv.cvtColor(pic,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR),1-sat,0)
 # Restrained detail recovery before upsampling, no temporal filtering.
 pic=cv.addWeighted(pic,1.145,cv.GaussianBlur(pic,(5,5),.97),-.145,0)
 if fit=='fit':
  pic=cv.resize(pic,(1872,1080),interpolation=cv.INTER_LANCZOS4)
  pic=cv.copyMakeBorder(pic,0,0,24,24,cv.BORDER_REFLECT_101)
 else:pic=cv.resize(pic,(1920,1080),interpolation=cv.INTER_LANCZOS4)
 return pic
@functools.lru_cache(maxsize=28)
def tag(kind,fields):
 color='#ffeece';gold='#e3bd82';paper='#fff7e8'
 im=Image.new('RGBA',(1480,316));d=ImageDraw.Draw(im)
 def line(x,y,s,n,c=paper,f=SC,space=0):
  face=ImageFont.truetype(f,n)
  for char in s:
   d.text((round(x),y),char,fill=c,font=face,anchor='ls',stroke_width=0)
   x+=face.getlength(char)+space
 if kind=='main':
  line(44,60,fields[1],23,gold,SERIF,5)
  line(38,173,fields[0],84,paper,SC,13)
  d.line([(44,206),(178,206)],fill=gold,width=2)
  line(45,261,fields[2],29,color,SC,2)
 elif kind=='credit':
  line(46,55,fields[0],27,gold,SERIF,3)
  line(44,130,fields[1],35,paper,SC,1)
  line(44,191,fields[2],32,color)
 elif kind=='status':
  line(46,81,fields[0],32,gold,SC,3)
 elif kind in ('small','count'):
  d.polygon([(37,68),(45,59),(53,68),(45,77)],fill=gold)
  line(77,83,fields[0],41,paper,SC,3)
  if fields[1]:line(78,139,fields[1],29,gold,SC,3)
 else:raise ValueError(kind)
 bb=im.getbbox();im=im.crop((max(0,bb[0]-36),max(0,bb[1]-36),bb[2]+36,bb[3]+36))
 ar=np.asarray(im);mask=(ar[:,:,3]/255.).astype('f')
 halo=cv.GaussianBlur(mask,(0,0),10)
 return ar[:,:,2::-1].astype('f'),mask[:,:,None],np.minimum(halo*1.91,.72)[:,:,None]
@functools.lru_cache(maxsize=12)
def falloff(w,h):
 # Smooth local density behind the type, with no hard panel edges.
 yy,xx=np.ogrid[-1.:1.:complex(0,h),-1.:1.:complex(0,w)]
 return np.exp(-1.9*(xx**4+yy**4)).astype('f')[:,:,None]
def graphic(pic,desc,t):
 _,a,b,x,y,kind,*fields=desc
 q=smooth(min((t-a)/min(.48,(b-a)*.18),(b-t)/min(.43,(b-a)*.17)))
 if q==0:return
 pix,mask,shadow=tag(kind,tuple(fields));h,w=mask.shape[:2]
 x=int(x*1920)-36;y=int(y*1080)-36
 assert x>=0 and y>=0 and x+w<=1920 and y+h<=1080,desc
 if kind!='status':
  left=max(0,x-175);right=min(x+w+185,1920)
  top=max(0,y-115);bottom=min(y+h+136,1080)
  under=pic[top:bottom,left:right]
  strength=.48 if kind in ('main','credit') else .39
  under[:]=np.uint8(under*(1-strength*q*falloff(right-left,bottom-top)))
 dest=pic[y:y+h,x:x+w]
 alpha=mask*q
 dest[:]=np.clip(dest*((1-shadow*q)*(1-alpha))+pix*alpha,0,255).astype(np.uint8)
@functools.lru_cache(maxsize=1)
def glyphs():
 # Follow the original SVG transforms, path order, winding and aspect ratio.
 data=(W.parents[2]/'Reference/Shot-References/Nomai-Coordinates.svg').read_bytes()
 assert hashlib.sha256(data).hexdigest()=='99074c6835bc98928b610627265707ab4f9b0557d76a9fcc5c94f2ea2c0f4566'
 items=re.findall(r'transform="scale\(50\) translate\(([\d.]+),([\d.]+)\)">\s*<path d="([^"]+)"',data.decode())
 result=[]
 for x,y,path in items:
  pts=np.array([[float(n) for n in token[1:].split(',')] for token in path.split()])
  result.append((pts+[float(x),float(y)])*100+[0,3.125])
 assert list(map(len,result))==[3,4,6]
 return result
def screen(pic,config,f,t):
 # Four points on the display in 1920x1080 delivery coordinates, TL TR BR BL.
 keys=config['keys'];points=np.array([row[1:] for row in keys])
 c=np.float32([np.interp(f,[k[0] for k in keys],v) for v in points.T]).reshape(4,2)
 assert cv.contourArea(c,oriented=True)>0
 M=cv.getPerspectiveTransform(np.float32([[0,0],[375,0],[375,150],[0,150]]),c)
 mask=np.zeros((1080,1920),np.uint8)
 for pts,on in zip(glyphs(),config['on']):
  q=smooth((t-on)/config.get('draw',.26))
  if q<=0:continue
  j=min(int(q*(len(pts)-1)),len(pts)-2)
  tip=pts[j]+(pts[j+1]-pts[j])*(q*(len(pts)-1)-j)
  projected=cv.perspectiveTransform(np.float32([np.concatenate([pts[:j+1],[tip]])]),M)[0]
  width=max(3,round(np.linalg.norm(c[1]-c[0])*.017))
  cv.polylines(mask,[np.int32(np.round(projected))],False,255,width,cv.LINE_AA)
  for point in projected:cv.circle(mask,tuple(np.int32(point)),round(width*.78),255,-1,cv.LINE_AA)
 if not mask.any():return
 tiny=cv.resize(mask,(480,270),interpolation=cv.INTER_AREA)
 glow=cv.resize(cv.GaussianBlur(tiny,(11,11),2.1),(1920,1080))
 reflected=cv.resize(cv.GaussianBlur(cv.resize(tiny,(120,68)),(21,21),4.8),(1920,1080))
 tint=np.uint8(np.clip((glow.astype('f')*.98+reflected*1.7+mask*1.0)[:,:,None]*[.46,.84,1.05],0,255))
 cv.add(pic,tint,dst=pic)
@functools.lru_cache(maxsize=1)
def lens():
 y,x=np.mgrid[-1:1:270j,-1:1:480j].astype('f')
 return x,y,np.sqrt((x*.88)**2+y**2)
def projection(pic,key,t):
 # The receiving dish, the cylinder and the translator are brief memories lit through one lens.
 x,y,r=lens()
 if key in ('R5a','R5b','R5c'):
  q=smooth((t-104.5)/.34)*smooth((108.75-t)/.36)
  edge=smooth((t-104.43)/.18)*smooth((108.72-t)/.18)
  border=np.clip((r-.49)*1.72,0,1)
  m=1-edge*.68*border**1.32
  glow=cv.GaussianBlur(cv.resize(pic,(480,270)),(21,21),7)
  radiance=glow*(np.float32([.053,.087,.132])*q)
  image=pic
  dark=cv.resize(np.uint8(m*255),(1920,1080))
  cv.multiply(image,cv.merge([dark,dark,dark]),dst=pic,scale=1./255)
  light=np.exp(-((r-(.79+.035*np.sin((t-104.5)*1.82)))/.15)**2)*q
  mix=np.float32([11,26,38])*light[:,:,None]+radiance
  cv.add(pic,cv.resize(np.uint8(mix),(1920,1080)),dst=pic)
 elif key=='R4' or key=='R6':
  # Filtered reflection of the remembered pulse, coming from screen left.
  tt=t-(101.98 if key=='R4' else 109.72)
  dst=np.zeros((270,480,3),'f')
  if key=='R4':
   for j in range(3):
    a=tt-j*.415
    if 0<a<1.65:
     band=np.exp(-((r-(a*.81))/.089)**2)*smooth(a/.11)*smooth((1.65-a)/1.16)
     dst+=band[:,:,None]*np.float32([18,27,7])
  power=smooth((t-108.68)/1.27)*smooth((113.52-t)/2.49) if key=='R6' else smooth((t-103.33)/.95)
  pool=np.exp(-((x+.33)**2*2.4+(y+.14)**2*1.36))
  dst+=(pool*power)[:,:,None]*np.float32([2,13,27])
  cv.add(pic,cv.resize(np.uint8(dst),(1920,1080)),dst=pic)
 return pic
def overlay(pic,row,f,t):
 key=row['id']
 if key in screens:screen(pic,screens[key],f,t)
 if key in ['R4','R5a','R5b','R5c','R6']:projection(pic,key,t)
 for desc in titles:
  if key==desc[0] or (key=='D6b' and desc[0]=='D6'):graphic(pic,desc,t)
 if t<.4 or t>169.4:pic=cv.convertScaleAbs(pic,alpha=.102+.898*smooth(min(t/.4,(170-t)/.6)))
 return pic
def readrow(row,w=1920):
 path=W/row['file'];a=int(row['first'])-1;b=int(row['last']);k=int(row['src_first'])-1
 vc=cv.VideoCapture(str(path));assert vc.isOpened(),path
 for _ in range(k):assert vc.grab()
 ix=k-1
 for f in range(a,b):
  want=k+source(f)-source(a)
  if want>ix:
   assert want==ix+1
   ok,x=vc.read();assert ok
   ix=want
   if row['src_id']=='B3':x=cv.transform(x,np.float32([[.67,.06,0],[.11,.944,0],[-.16,.065,1.01]]))
   pic=overlay(base(x,row['grade'],row['fit']),row,ix+1,(f+.5)/30)
   if w!=1920:pic=cv.resize(pic,(w,w*9//16),interpolation=cv.INTER_AREA)
  yield pic
 assert ix+1==int(row['src_last'])
 vc.release()
def export(rows,path,width=1920,preview=False):
 t0=time.monotonic();first=int(rows[0]['first'])-1;end=int(rows[-1]['last']);n=end-first
 assert sum(int(r['frames']) for r in rows)==n
 assert all(r['file'] and Path(r['file']).is_file() for r in rows)
 cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s:v',f'{width}x{width*9//16}','-framerate','30','-i','pipe:0','-ss',str(first/30),'-t',str(n/30),'-i','Audio/Mix.wav','-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','veryfast' if preview else 'slow','-threads:v','6','-crf','17' if preview else '15','-profile:v','high','-level:v','4.1','-g','90','-video_track_timescale','30000','-c:a','aac','-profile:a','aac_low','-b:a','256k','-ar','48000','-ac','2','-disposition:a:0','default','-metadata','title=信号抵达之后','-metadata','artist=非官方同人作品 · MikoWorks / Andrew Prahlow','-metadata','comment=Outer Wilds and Echoes of the Eye by Mobius Digital | Spoilers | Covers by youtube.com/@miko-works | Non-commercial','-movflags','+faststart',str(path)]
 log=W/'QA/Logs'/(Path(path).stem+'-edit.json')
 data={'args':cmd,'clips':[]};p=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for row in rows:
   count=0;rh=hashlib.sha256()
   for x in readrow(row,width):
    raw=x.tobytes();rh.update(raw);p.stdin.write(raw);count+=1
   assert count==int(row['frames'])
   data['clips'].append(dict(id=row['id'],frames=count,source=row['file'],hash_bgr=rh.hexdigest(),elapsed=round(time.monotonic()-t0,3)))
   print(row['id'],count,round(time.monotonic()-t0,2),flush=True)
 finally:p.stdin.close()
 assert p.wait()==0
 data['elapsed']=time.monotonic()-t0;log.write_text(json.dumps(data,ensure_ascii=False,indent=1))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--timeline',default='Edit/Cuts.csv')
 p.add_argument('--range',nargs=2,metavar=('START_ID','END_ID'))
 p.add_argument('--output');p.add_argument('--preview',action='store_true')
 a=p.parse_args();rows=readcsv(a.timeline);ids=[r['id'] for r in rows]
 if a.range:rows=rows[ids.index(a.range[0]):ids.index(a.range[1])+1];assert a.output
 export(rows,a.output or ('Edit/Preview.mp4' if a.preview else 'Output/After-the-Signal.mp4'),960 if a.preview else 1920,a.preview)
