"""Gather actual playback measurements and test stream identity and distributed project links."""
from prep import *
import subprocess as sp,math,statistics,os,re
from verify_edit import hashpath
def playback(path):
 lines=path.read_text().splitlines()
 meta=json.loads(lines[0]);samples=[json.loads(x) for x in lines[1:]]
 assert samples and all(x[5]==1.0 for x in samples)
 muted=meta['mode']=='silent';full=meta['mode']!='spots'
 if full:assert samples[-1][-1] and abs(samples[-1][1]-280)<.07,path.name
 assert all(s[2]==muted for s in samples) and (muted or all(s[3]>0 for s in samples))
 row=dict(file=path.name,device=meta['sink'],version=meta['browser'],samples=len(samples),frames=samples[-1][8],dropped=samples[-1][9],first=samples[0][1],last=samples[-1][1],wall=samples[-1][0],ended=samples[-1][10],gain=samples[0][3],muted=muted)
 for t in [0,85,158,237,257,271,277]:
  slice_=[s for s in samples if t<=s[1]<t+2 and s[6]=='running' and not s[4]]
  assert slice_,(path,t)
  row[str(t)]=round(max(s[7] for s in slice_),8)
  if not muted and t<277:assert row[str(t)]>0,(path,t)
 print(row);return row
def verify():
 ids=set()
 for p in (Q/'Takes').glob('*-normal.jsonl'):
  lines=p.read_text().splitlines();pairs=json.loads(lines[0]);last=json.loads(lines[-1])
  assert last[-1] and last[1]==1 and last[2]==len(pairs)*120
  ids.update(i for pair in pairs for i in pair)
 assert ids=={r['id'] for r in rows(E/'Selections.csv')}
 print('candidate playback logs',len(ids))
 results=[playback(Q/(s+'-play.jsonl')) for s in ['Score-full','Mix-full','Motion-review-full','Motion-review-silent','out-wilds-mv-v2-full','Play-full','Play-spots','out-wilds-mv-v2.mp3-full']]
 write(Q/'Player.csv',results)
 out=W/'Output';dig=[]
 for name in ['out-wilds-mv-v2.mp4','out-wilds-mv-v2-PCM.mov']:
  dig.append(sp.check_output(['ffmpeg','-v','error','-i',str(out/name),'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip())
 assert dig[0]==dig[1];print('identical video',dig[0])
 (Q/'video-sha256.txt').write_text(dig[0]+'\n')
 for link in re.findall('(?:href|poster|src)="(.+?)"',(out/'Play.html').read_text()):
  if not link.startswith('https://'):assert (out/link).is_file(),link
 for name in ['out-wilds-mv-v2','out-wilds-mv-v2-PCM','Motion-review','Master24']:
  info=json.loads((Q/(name+'-timing.json')).read_text())
  assert not info['black'] and not info['noncadence_exact']
 for name in ['Score','Mix','out-wilds-mv-v2','out-wilds-mv-v2-PCM','out-wilds-mv-v2.mp3']:
  info=json.loads((Q/(name+'.audio.json')).read_text());assert not info['clip'] and max(info['peak'])<0 and min(info['rms'])>-50
  if name!='Score':assert not info['quiet_60']
 for name in ['out-wilds-mv-v2','out-wilds-mv-v2-PCM','out-wilds-mv-v2.mp3']:
  info=json.loads((Q/(name+'-mixmatch.json')).read_text());assert all(abs(x['lag'])<=1 and x['correlation']>.96 for x in info)
 for name in ['Home','Letter','Eye','Coordinates','Encore','Light']:
  with Image.open(out/'Stills'/(name+'.png')) as im:assert im.size==(1920,1080)
 with (Q/'delivered.sha256').open('w') as f:
  for p in sorted([x for x in out.rglob('*') if x.is_file()]+[*(W/'Audio').glob('*.wav'),W/'Audio/Cues.csv',W/'Audio/Routing.json',E/'Cuts.csv',E/'Keyframes.csv',E/'Finish.json',E/'Selections.csv',E/'Titles.ass',W/'README.md',W/'Credits.md']):print(hashpath(p),'',p.relative_to(W),file=f)
if __name__=='__main__':verify()
