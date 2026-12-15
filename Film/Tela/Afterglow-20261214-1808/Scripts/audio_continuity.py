"""Measure stereo sample steps, local transients and the final fade, using full decoded audio."""
from delivery_check import *
def inspect(tag,p):
 x=np.frombuffer(capture(['ffmpeg','-v','error','-xerror','-i',str(p),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']),'f').reshape(-1,2)[:8160000]
 assert len(x)==8160000 and np.all(np.isfinite(x))
 dx=np.abs(np.diff(x,axis=0))
 def meter(r):
  t,c=np.unravel_index(np.argmax(r),r.shape)
  return dict(sample=int(t)+1,at_s=round(float(t+1)/48000,6),channel='LR'[c],step=round(float(r[t,c]),6))
 # 1 ms differential peak around each edit, independent of the transitions on the music timeline.
 data=[]
 for e in readcsv('Edit/Cuts.csv')[1:]:
  a=(int(e['first'])-1)*1600
  data.append(dict(id=e['id'],frame=int(e['first']),step_at_edit=float(dx[a-1].max()),max_near_edit=float(dx[a-25:a+24].max())))
 # Flag isolated steps over 5% full scale that are also over 16 times the RMS derivative in the preceding and subsequent 10ms.
 peaks=dx.max(axis=1)
 ids=np.flatnonzero(peaks>.05);isolated=[]
 for i in ids:
  if i<500 or i>len(dx)-500:continue
  if peaks[i]!=peaks[i-24:i+25].max():continue
  floor=np.sqrt((np.mean(peaks[i-500:i-20]**2)+np.mean(peaks[i+20:i+500]**2))/2)
  if peaks[i]>16*floor:isolated.append([int(i)+1,round((i+1)/48000,6),float(peaks[i]),float(floor)])
 # Check highlighted transients against local fireplace crackle at its original sample position.
 from music_map import read,R
 import ast
 loops=[node for node in ast.walk(ast.parse(Path("Scripts/score.py").read_text())) if isinstance(node,ast.For) and 'Sound/fire.wav' in ast.unparse(node)]
 times=ast.literal_eval(loops[-1].iter)
 fire=read(R/'Sound/fire.wav')
 sources=[]
 for n,t,step,floor in isolated:
  for at,d,db,pos in times:
   if at<t<at+d:
    k=n-round((at-pos)*48000)
    def clip(y,i):return np.diff(y[i-100:i+100],axis=0).ravel()
    sources.append(dict(sample=n,fire_pcm_sample=k,fire_s=round(k/48000,6),local_derivative_correlation=round(float(np.corrcoef(clip(x,n),clip(fire,k))[0,1]),5)))
 print('fire matches',len(sources),'of',len(isolated),[z['local_derivative_correlation'] for z in sources])
 obj=dict(source_test=sources,file=str(p),samples=len(x),peak_step=meter(dx),peak_edit_step=max(data,key=lambda d:d['step_at_edit']),peak_within_1ms=max(data,key=lambda d:d['max_near_edit']),isolated=isolated,last_5ms=levels(x[-240:]),start_5ms=levels(x[:240]),L_R_corr=float(np.corrcoef(x.T)[0,1]))
 Path('QA/Checks/'+tag+'-transients.json').write_text(json.dumps(dict(**obj,edits=data),indent=2))
 print(tag,obj['peak_step'],obj['peak_edit_step'],len(isolated),isolated[:5],obj['L_R_corr'],[c['peak_dBFS'] for c in obj['last_5ms']])
if __name__=='__main__':
 for tag,name in [('mix','Audio/Mix.wav'),('master','Output/After-the-Signal.mp4'),('soundtrack','Output/After-the-Signal.mp3'),('compatibility','Output/After-the-Signal.webm')]:
  if len(sys.argv)<2 or tag in sys.argv[1:]:inspect(tag,name)
