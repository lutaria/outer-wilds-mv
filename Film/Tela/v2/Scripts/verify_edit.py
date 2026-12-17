"""Audit editorial references without rendering and produce a portable raw-file index."""
from prep import *
import wave,math,collections,datetime,statistics,subprocess
def hashpath(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify_edit(complete):
 cuts=rows(E/'Cuts.csv')
 frames={k['key']:k for k in rows(E/'Keyframes.csv')}
 selections=rows(E/'Selections.csv')
 receipts={};refs={};seen=set();index=[];warnings=[]
 for p in sorted((Q/'Batches').glob('S??-v??.json')):
  b=json.loads(p.read_text());s=b['shot'];run=b['run'];receipts[run]=b
  m=json.loads((W/run).read_text())
  assert len(m['inputs'])==2 and m['backend']=='wsl-linux' and not m['join']
  assert m['prompts'] and '<Picture 1>' in m['prompts'][0] and '<Picture 2>' in m['prompts'][0]
  assert [cc['seed'] for cc in m['clips']]==b['seeds']
  for idx,c in enumerate(m['clips']):
   label=f"{s}v{b['revision']:02d}_{idx+1}"
   assert label not in seen;seen.add(label)
   src=Path(run).parent/c['file'];sheet=src.parent/c['sheet'];assert (W/sheet).is_file()
   qa=Q/'Takes'/(label+'.json')
   if complete:assert qa.is_file(),label
   pics=[]
   for num,q in enumerate(m['inputs']):
    assert Path(q).parent.name=='Keyframes'
    k=Path(q).stem
    q=K/Path(q).name
    if b['revision']==1 and s in ['S17','S18'] and num==0:q=Q/'Retakes'/(k+'-v1.png')
    if s=='S80' and b['revision'] in (1,2) and num==1:q=Q/'Retakes'/'K155-v2.png'
    ref=Path(q).resolve();assert ref.is_file(),ref
    if ref not in refs:refs[ref]=hashpath(ref)
    pics.extend([str(ref.relative_to(W)),refs[ref]])
   selected=cuts[int(s[1:])-1]['raw']==str(src)
   item=dict(id=label,seed=c['seed'],selected=selected,raw=str(src),sha256=hashpath(W/src),run=run,preview=str(sheet),input1=pics[0],sha1_input=pics[1],input2=pics[2],sha2_input=pics[3],version=m['version'],prompt=m['prompts'][0],startup=b['start_s'],generation=c['request_s'],encoded_cache=c['metrics'].get('cache_hit'),trim=c['trim_s'])
   index.append(item)
   if selected:
    r=cuts[int(s[1:])-1]
    if (W/r['prompt']).read_text().strip()!=m['prompts'][0].strip():warnings.append([s,'selected prompt differs from current text',run])
    assert int(r['seed'])==c['seed'] and r['run']==run and r['decision']
    assert any(x['raw']==str(src) and x['chosen']=='True' for x in selections)
 assert len(cuts)==80 and len(frames)==156
 used=set();end=0;final=0
 for n,r in enumerate(cuts):
  shot=r['shot'];a,b=int(r['in24']),int(r['out24'])
  assert a==end and int(r['first30'])==final+1 and r['start']==tc(a/24) and r['end']==tc(b/24),shot
  assert int(r['last30'])==math.floor(b/24*30+.5),shot
  assert plan['cuts'][n]['a']==a/24 and plan['cuts'][n]['b']==b/24
  assert 0<=int(r['in_src'])<int(r['out_src'])<=120 and int(r['out_src'])-int(r['in_src'])==b-a
  for k,t in [(r['k1'],a),(r['k2'],b)]:
   assert float(frames[k]['seconds'])*24==t,(shot,k,t)
   assert (W/frames[k]['image']).exists() and (W/frames[k]['ref_log']).exists()
   used.add(k)
  if r['transition'].startswith('连续'):assert r['k1']==cuts[n-1]['k2']
  final=int(r['last30']);end=b
  if complete:assert r['raw'] and sum(x['id'].startswith(shot) for x in index)>=2
 assert end==6720 and final==8400 and used==set(frames)
 if complete:assert len(selections)==len(index) and sum(i['selected'] for i in index)==80
 for f in ['Score','Mix','Cover','Voices','Ambience','Foley']:
  with wave.open(str(W/'Audio'/(f+'.wav'))) as wav:assert (wav.getframerate(),wav.getnchannels(),wav.getnframes(),wav.getsampwidth())==(48000,2,13440000,3)
 write(Q/'SourceIndex.csv',index)
 timings=dict(batches=len(receipts),selected=sum(i['selected'] for i in index),takes=len(index),shots=len(set(i['id'][:3] for i in index)),bootstrap_s=sum(b['start_s'] for b in receipts.values()),generation_s=sum(x['generation'] for x in index),trim_s=sum(x['trim'] for x in index),cached=sum(x['encoded_cache']==True for x in index),first_mean_s=statistics.mean(x['generation'] for x in index if not x['encoded_cache']),cached_mean_s=statistics.mean(x['generation'] for x in index if x['encoded_cache']),warnings=warnings)
 (Q/'EditAudit.json').write_text(json.dumps(timings,indent=2,ensure_ascii=False));print(timings)
 if complete:assert not warnings,warnings
if __name__=='__main__':verify_edit('--workprint' not in sys.argv)
