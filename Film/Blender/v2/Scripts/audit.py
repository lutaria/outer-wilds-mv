import sys,pathlib,time,csv,json,os,itertools,hashlib
sys.path.insert(0,'Scripts/lib')
import cv2,numpy as np,av
from cut import F,shots
from pathlib import Path
from PIL import Image,ImageDraw
cv2.setNumThreads(1)
def audit(mode):
 filename=Path({'pre':'QA/Previs.mp4','final':'Output/out-wilds-mv-v2.mp4','alt':'Output/out-wilds-mv-v2.webm'}[mode])
 o=Path('QA')/(mode+'_review');o.mkdir(exist_ok=True)
 cont=av.open(str(filename));v=cont.streams.video[0];v.thread_type='AUTO';v.codec_context.thread_count=6
 fingerprints=[];ii=iter(cont.decode(v));data=[];rows=[];prev=None;old=0;out=[];worst=[]
 for si,(name,m)in enumerate(shots.items()):
  picks={int(round(1+(m['n']-1)*u)):k for k,u in enumerate([.005,.16,.34,.5,.69,.86,.993])}
  if not si%12:page=Image.new('RGB',(224*7,12*146),(9,14,18));d=ImageDraw.Draw(page)
  y=si%12*146;d.text((3,y),str(m['id'])+'   '+name+'   '+str(m['start'])+' - '+str(m['end']))
  delta=[]
  for j in range(1,m['n']+1):
   fr=next(ii);i=m['start']+j-1;t=float(fr.time);expected=(i-1)/30
   if abs(t-expected)>(.01 if mode=='alt' else .0001):out.append([i,'pts',round(t-expected,5)])
   small=fr.reformat(width=224,height=126,format='rgb24',interpolation='BILINEAR').to_ndarray()
   gray=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
   fingerprints.append(cv2.resize(gray,(48,27),interpolation=cv2.INTER_AREA))
   diff=cv2.absdiff(gray,prev).mean() if prev is not None else 0
   mn,st=cv2.meanStdDev(gray);val=float(mn[0,0]);st=float(st[0,0]);block=(gray<6).mean();white=(gray>246).mean()
   if i>1 and diff<.003:out.append([i,'duplicate?',float(diff)])
   if val<5 or block>.985:out.append([i,'black?',val])
   if white>.83:out.append([i,'flash',round(float(white),4)])
   if j>1:
    delta.append(float(diff))
    if diff>38:worst.append([round(float(diff),2),i,name])
   data.append((i,name,j,round(t,6),round(val,3),round(st,3),round(float(diff),4),round(float(block),4),round(float(white),4)))
   if j in picks:page.paste(Image.fromarray(small),(224*picks[j],y+16))
   prev=gray;old=i
  rows.append([name,m['start'],m['end'],round(min(delta),3),round(float(np.median(delta)),3),round(max(delta),3)])
  if si%12==11:page.save(o/f'roll{si//12}.jpg',quality=91)
  print(name,i,round(t,2),rows[-1][-3:],flush=True)
 assert next(ii,None)==None and old==F
 np.save(o/'reference.npy',np.stack(fingerprints))
 with open(o/'frames.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['frame','shot','local','pts','mean','stdev','diff','black','white']);wr.writerows(data)
 with open(o/'motion.csv','w')as f:csv.writer(f).writerows(rows)
 result={'frames':old,'video':v.codec_context.name,'width':v.width,'height':v.height,'fps':str(v.average_rate),'duration':float(cont.duration/1e6),'suspect':out,'cutsWithin':sorted(worst,reverse=True)[:35],'bytes':filename.stat().st_size}
 json.dump(result,open(o/'scan.json','w'),indent=1);print(str(result)[:1300]);cont.close()
if __name__=='__main__':audit(sys.argv[1])
