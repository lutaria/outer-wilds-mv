"""Extract PNGs and direct frame evidence from the actual release by decoded presentation time."""
from pathlib import Path
import sys,csv,av,collections
from PIL import Image,ImageDraw
from cut import shots,tc
picks={
'water':(59,'环星倒影'),'scope':(74,'循声望去'),'sail':(84,'离乡'),
'choice':(43,'选择'),'jail':(13,'门内'),'receive':(44,'捕获'),
'crash':(64,'失航'),'forge':(67,'未竟的研究'),'loop':(121,'探测轨迹'),
'pair':(57,'三眼'),'eyes':(69,'四眼'),'gaze':(64,'观察者'),
'free':(153,'再见三锁之门'),'doubt':(65,'认出信号'),'release':(82,'迟来的回应'),
'palms':(65,'手心的光'),'peace':(82,'凝视'),'input':(124,'三组坐标'),
'arrive':(66,'抵达'),'arch':(24,'眼前的岩门'),'cello':(131,'弓弦'),
'circle':(33,'第七人'),'spark':(92,'合而为一'),'birth':(56,'新生')}
features=['scope','sail','choice','jail','receive','crash','forge','eyes','gaze','doubt','palms','arch','cello','circle','birth']
pairs=[('jail',11),('jail',164),('free',1),('free',160),('open',65),('receive',42),('echo',61),('heard',43),('forge',74),('ruin',52),('ash',40),('activate',64),('found',45),('deep',43),('input',124),('fly',27),('bridge',41),('fly',41),('crash',114),('wreck',12)]
def gl(n,j):return shots[n]['start']-1+j
def fetch(c,v,frames):
 pending=set(frames);out={}
 while pending:
  wanted=min(pending)
  c.seek(int((wanted-1)/(30*v.time_base)),stream=v)
  for fr in c.decode(v):
   i=round(fr.pts*v.time_base*30)+1
   if i in pending:
    assert abs(float(fr.time)-(i-1)/30)<.0001
    out[i]=fr.reformat(format='rgb24',src_colorspace='ITU709').to_image()
    pending.remove(i)
   if not pending or (i>=wanted and min(pending)-i>120) or i>min(pending):break
  assert wanted not in pending,wanted
 return out
def grid(images,order,cols,w,dest,heads=True):
 h=w*9//16;blank=21 if heads else 0;row=h+blank+3
 canvas=Image.new('RGB',(cols*(w+3)-3,row*((len(order)+cols-1)//cols)-3),(13,16,22))
 d=ImageDraw.Draw(canvas)
 for pos,i in enumerate(order):
  x=pos%cols*(w+3);y=pos//cols*row
  canvas.paste(images[i].resize((w,h),Image.Resampling.LANCZOS),(x,y))
  if heads:d.text((x+4,y+h+4),'F%04d     '%i+tc(i-1),fill=(226,227,218))
 canvas.save(dest,quality=95,subsampling=0)
def main(pre=False):
 dest=Path('QA/ExtractTest'if pre else 'Output/Stills');dest.mkdir(exist_ok=True)
 with av.open('QA/Previs.mp4'if pre else 'Output/out-wilds-mv-v2.mp4')as c:
  v=c.streams.video[0];v.thread_type='AUTO';v.codec_context.thread_count=4
  ids=[gl(n,j) for n,(j,_) in picks.items()]
  ab=[gl(*k)for k in pairs];shock=list(range(2913,2925))
  imgs=fetch(c,v,ids+ab+shock)
  with open(dest/'index.csv','w',encoding='utf-8-sig')as f:
   w=csv.writer(f);w.writerow(['镜号','内容','时间码','全片帧','PNG'])
   for n,(j,label)in picks.items():
    i=gl(n,j);name=f"{shots[n]['id']}_{n}_{i:04}.png";im=imgs[i]
    assert im.size==((480,270)if pre else (1920,1080))
    im.save(dest/name,compress_level=2)
    w.writerow([shots[n]['id'],label,tc(i-1),i,name])
  grid(imgs,[gl(n,picks[n][0]) for n in features],3,528,dest/'Preview.jpg' if pre else 'Output/Highlights.jpg',False)
  grid(imgs,ab,4,384,dest/'matches.jpg'if pre else 'QA/VisualMatches.jpg')
  grid(imgs,shock,3,400,dest/'shock.jpg'if pre else 'QA/Shock.jpg')
  print('Extracted',len(picks),'exact frames,',len(imgs),'unique stills checked')
if __name__=='__main__':main('--sample'in sys.argv)
