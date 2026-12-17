"""Score every permitted pair of handles for a cut, then read the adjoining 24 source frames."""
from inspect_takes import *
def options(p,q):
 x=next(r for r in rows(E/'Cuts.csv') if r['shot']==p);y=next(r for r in rows(E/'Cuts.csv') if r['shot']==q)
 left=int(x['out24'])-int(x['in24']);right=int(y['out24'])-int(y['in24'])
 takes=collect([p,q]);arr={r['id']:readframes(W/r['raw'],4) for r in takes}
 scores=[]
 for s in [r['id'] for r in takes if r['shot']==p]:
  for t in [r['id'] for r in takes if r['shot']==q]:
   a=arr[s];b=arr[t]
   def pair(i,j):
    am=a[i-1].astype('f');bm=b[j].astype('f')
    lead=am-a[i-2].astype('f');trail=b[j+1].astype('f')-bm
    cost=delta(am,bm);ma=delta(lead,trail)
    mv=.5*(abs(lead).mean()+abs(trail).mean())
    score=cost+.25*ma+.032*(abs(i-left-int(x['in_src']))+abs(j-int(y['in_src'])))
    return dict(score=round(float(score),3),first=s,second=t,first_in=i-left,second_in=j,delta=round(cost,3),neighbor=round(float(mv),3),direction=round(ma,3))
   best=sorted([pair(i,j) for i in range(left,121) for j in range(0,121-right)],key=lambda z:z['score'])
   print('best',best[0],'center',pair(int(x['out_src']),int(y['in_src']))['delta'])
   scores+=best
 scores.sort(key=lambda a:a['score']);out=Q/'Seams';out.mkdir(exist_ok=True)
 write(out/(p+'-'+q+'-handles.csv'),scores)
 for f in range(0,4):
  best=scores[0];s,t=best['first'],best['second'];i,j=int(best['first_in'])+left,int(best['second_in'])
  imgs=[*arr[s][i-12:i],*arr[t][j:j+12]]
  mat=np.vstack([np.hstack(imgs[k:k+6]) for k in range(0,24,6)])
  cv2.imwrite(str(out/(s+'--'+t+'.jpg')),mat,[cv2.IMWRITE_JPEG_QUALITY,95])
  scores=[z for z in scores if z['first']!=s or z['second']!=t]
  if not scores:break
if __name__=='__main__':options(sys.argv[1],sys.argv[2])
