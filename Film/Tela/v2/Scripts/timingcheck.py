from prep import *
import numpy as np,sys
sys.path.insert(0,str(W/'Scripts/deps'))
import cv2
cv2.setNumThreads(2)
v=cv2.VideoCapture(str(Q/'Timing-only.mp4'))
seq=[]
for r in rows(E/'Cuts.csv'):
 a,b=int(r['in24']),int(r['out24']);m=(a+b)//2
 for j,name in [(a,r['k1']),(m,r['k2'])]:
  seq.append((j,name))
err=[];scene=[];k=0;proof=[]
for i in range(6720):
 ok,x=v.read();assert ok,i
 if k<len(seq) and seq[k][0]==i:
  j,n=seq[k];im=cv2.imread(str(K/(n+'.png')))
  a=cv2.resize(x,(160,90),interpolation=cv2.INTER_AREA);b=cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA)
  err.append(dict(at=i,key=n,delta=float(cv2.absdiff(a,b).mean())))
  cv2.putText(a,n,(2,12),0,.34,(0,0,0),3,cv2.LINE_AA);cv2.putText(a,n,(2,12),0,.34,(255,255,255),1,cv2.LINE_AA)
  proof.append(a);k+=1
assert k==160 and not v.read()[0]
write(Q/'Timing-check.csv',err);print(len(err),sorted(err,key=lambda e:e['delta'],reverse=True)[:5])
for j in range(0,len(proof),80):cv2.imwrite(str(Q/f'board{j}.jpg'),np.vstack([np.hstack(proof[t:t+8]) for t in range(j,j+80,8)]))
