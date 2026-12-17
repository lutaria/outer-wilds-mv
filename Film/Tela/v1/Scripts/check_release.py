"""Reopen delivered files; check links, timebases, hashes, cuts, color output, clicks and loopback."""
from timeline import *
import hashlib,re,urllib.parse
from PIL import Image
def read(p):return json.loads(Path(p).read_text())
def checksum(p):
 with Path(p).open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def verify():
 files=[]
 for a in ('master','compatibility','soundtrack'):
  q=read('QA/Checks/'+a+'-audit.json');files.append(q['file'])
  assert checksum(q['file'])==q['sha256']
  audio=q['audio'];assert audio['ebu']['dBTP']<-.3
  assert all(y['peak_dBFS']>-20 and not y['clips'] for y in audio['channels'])
  assert all(abs(x['offset_samples'])<24 and x['corr']>.99 for x in audio['offsets']),audio['offsets']
  bytype={r['codec_type']:r for r in q['ffprobe']['streams']}
  au=bytype['audio']
  assert au['sample_rate']=='48000' and au['channels']==2
  if a=='master':
   assert bytype['video']['codec_name']=='h264' and bytype['video']['display_aspect_ratio']=='16:9'
   assert au['codec_name']=='aac' and au['profile']=='LC' and au['disposition']['default']==1
   assert all(float(r['duration'])==170.0 for r in bytype.values())
   assert all(float(r['start_time'])==0 for r in bytype.values())
  if a!='soundtrack':
   vi=q['video'];v=bytype['video']
   assert vi['decoded']==5100 and not vi['black_frames'] and not vi['unexpected_exact']
   assert v['width']==1920 and v['height']==1080 and v['avg_frame_rate']=='30/1'
   assert vi['max_time_error_ms']<10
  if a=='compatibility':
   assert v['codec_name']=='vp9' and bytype['audio']['codec_name']=='opus'
  if a=='soundtrack':assert bytype['audio']['codec_name']=='mp3'
 for tag in ['master','silent-master','alternative']:
  d=read(f'QA/Checks/{tag}-device.json')
  assert d['trusted'] and d['ended'] and d['clock']==1 and d['player_frames']==5100
  if not tag.startswith('silent'):
   assert not d['muted'] and d['volume']>0 and all(min(k['peak_rms'])>-80 for k in d['player_meter'])
   assert all(x['similarity']>.98 for x in d['loopback'])
   assert all(x['peak_dBFS']> -18 for x in d['device_levels'])
  else:assert d['muted'] and all(x['peak_dBFS']< -75 for x in d['device_levels'])
 a=read('QA/Checks/music-player.json');assert a['trusted'] and a['source'].endswith('.mp3') and all(min(x['peak_rms'])>-80 for x in a['windows'])
 o=read('QA/Checks/offline-switches.json');assert len(o['tests'])==4 and o['unmute']
 comparison=read('QA/Checks/compare.json')
 assert comparison['aligned_frames']==5100 and comparison['ssim_mean']>.965
 solo=read('QA/Checks/solo-final-device.json')
 assert solo['trusted'] and solo['ended'] and solo['clock']==1 and not solo['muted']
 assert min(q['similarity'] for q in solo['loopback'])>.98
 assert read('QA/Checks/remix-pictures.json')['same_picture']
 match=read('QA/Checks/silent-picture-match.json')
 assert match['frame_times_equal'] and all(match['same_image'].values())
 selected=read('QA/Checks/piano.json')
 assert len(selected)==3 and sum(len(d['levels']) for d in selected)==9
 assert all(d['trusted'] and d['volume']>.0 and not d['muted'] and d['rate']==1 and checksum(d['source'])==d['sha256'] for d in selected)
 assert read('QA/Checks/recut-compare.json')['all_hashes_identical']
 docs=read('QA/Checks/coordinate-check.json')
 assert all([g['vertices'] for g in x['lines']]==[3,4,6] and min(g['fraction_above_160'] for g in x['lines'])>.85 for x in docs.values())
 pictures=sorted(Path('Output/Stills').glob('*.png'));assert len(pictures)>=10
 stills=readcsv('QA/Checks/Stills.csv')
 assert len(pictures)==len(stills)==13 and all(s['exact']=='True' for s in stills)
 for p in pictures:
  with Image.open(p) as im:assert im.size==(1920,1080);im.verify()
 files+=['Output/Play.html','Audio/Mix.wav']+[str(p) for p in pictures]
 for row in readcsv('QA/Checks/AudioSources.csv'):assert checksum(row['stem'])==row['sha256']
 Path('QA/delivered.sha256').write_text(''.join(f'{checksum(p)}  {p}\n' for p in files))
 for p in map(Path,['README.md','Credits.md','QA/Report.md','Audio/Notes.md','Output/Play.html']):
  links=re.findall(r'\]\(([^)]+)\)',p.read_text()) if p.suffix=='.md' else re.findall(r'(?:href|src|poster)="([^"]+)"',p.read_text())
  for h in links:
   if h.startswith(('https://','http://','#')):continue
   path=(p.parent/urllib.parse.unquote(h.split('#')[0]))
   assert path.exists(),(str(p),str(path))
 print('PASS',len(files),'media and entry hashes,',len(pictures),'HD PNGs, all links on disk, source audio and playback evidence verified.')
if __name__=='__main__':verify()
