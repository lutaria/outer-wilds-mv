"""Read back the edited decision list, original manifests, motion stats and player records."""
from timeline import *
import hashlib, subprocess as sp, statistics
def sha(p):
 with Path(p).open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def load(p):return json.loads(Path(p).read_text())
def inventory():
 pool=index();ed=readcsv('Edit/Cuts.csv'); assert len(pool)==len(readcsv('Edit/Candidates.csv'))
 assert len(ed)==len(list(loadrows())) and ed[0]['first']=='1' and ed[-1]['last']=='5100'
 assert [int(r['first']) for r in ed]==[1]+[int(r['last'])+1 for r in ed[:-1]]
 assert all(r['decision']!='待选' for r in readcsv('Edit/Candidates.csv'))
 prompts={p.read_text().strip():str(p) for p in Path('Prompts').glob('*.txt')}
 reserved={};used=set();stats=[];batches=[];clipids={}
 for p in sorted(Path('Runs').glob('*/run.json')):
  obj=load(p);clips=obj['clips']
  assert obj['backend']=='wsl-linux' and obj['cfg']==1
  batches.append(dict(manifest=str(p),clips=len(clips),first_seed=obj['seed'],count=obj['count'],startup=obj.get('startup_s',''),request=round(sum(c['request_s'] for c in clips),3),trim=round(sum(c['trim_s'] for c in clips),3),total=obj.get('total_s',''),cache_hits=sum(c['metrics']['cache_hit'] for c in clips)))
  for clip in clips:clipids[str(clip['seed'])]=clip
 for row in ed:
  key=row['id'];seed=row['seed'];s=pool[seed]
  assert row['file']==s['file'] and row['prompt']==s['prompt'] and row['refs']==s['refs']
  first,last,p,q=[int(row[k]) for k in ['first','last','src_first','src_last']]
  assert last-first+1==int(row['frames']) and row['tc_in']==tc(first-1) and row['tc_out']==tc(last)
  assert q-p==source(last-1)-source(first-1) and 1<=p<=q<=120
  assert not used.intersection((seed,z) for z in range(p,q+1))
  used.update((seed,z) for z in range(p,q+1))
  reserved.setdefault(seed,[]).append(key)
 for seed,s in pool.items():
  p=Path(s['file']);m=load('QA/Checks/'+p.stem+'.json')
  h=sha(p);assert m['sha256']==h
  assert (p.parent/clipids[seed]['sheet']).is_file()
  assert s['prompt'] in prompts
  assert all(Path(f).is_file() for f in s['refs'].split(' | '))
  tag={'714500':'R6a','714501':'R6b','714510':'V4','714520':'F4','715000':'B2'}.get(seed,'v'+seed)
  record=Path('QA/Checks')/(tag+'-player.json')
  tr=load(record)
  assert tr['trusted'] and tr['ended'] and tr['rate']==1 and tr['currentTime']>=4.999
  frames,dropped=tr['log'][-1][-2:]
  assert frames==120 and not dropped,(seed,frames,dropped)
  stats.append(dict(seed=seed,cut=' '.join(reserved.get(seed,[])),file=str(p),prompt=prompts[s['prompt']],sha256=h,player=str(record),frames=frames,dropped=dropped,source_unique=m['unique'],max_pts_err=m['max_ptserr'],low=m['low'],jumps=m['jumps'],min_luma=min(m['luma']),max_luma=max(m['luma']),cache=s['cache'],request_s=s['request_s'],trim_s=s['trim_s']))
 savecsv('QA/Checks/SourceAudit.csv',stats);savecsv('QA/Checks/BatchTimes.csv',batches)
 wav_counts=[]
 for stemname in list(load('Audio/Bus.json')['stems_dB'])+['Mix']:
  p=Path('Audio')/(stemname+'.wav')
  meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(p)]))['streams'][0]
  assert (meta['channels'],meta['sample_rate'],meta['duration_ts'],meta['codec_name'])==(2,'48000',8160000,'pcm_s24le')
  wav_counts.append(dict(stem=str(p),samples=meta['duration_ts'],sha256=sha(p)))
 savecsv('QA/Checks/AudioSources.csv',wav_counts)
 print(dict(cuts=len(ed),native_used=len(used),sources=len(reserved),candidates=len(pool),total_verif_seconds=5*len(pool),native_samples=120*len(pool),player_drops=sum(v['dropped'] for v in stats),exact_rep=sum(120-v['source_unique'] for v in stats),audiofiles=len(wav_counts)))
 print(dict(startup_s=sum(v['startup'] or 0 for v in batches),request_s=sum(v['request'] for v in batches),trim_s=sum(v['trim'] for v in batches),hits=sum(v['cache_hits'] for v in batches),batches=len(batches)))
if __name__=='__main__':inventory()
