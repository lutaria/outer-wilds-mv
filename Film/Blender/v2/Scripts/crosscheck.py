"""Check identical ordered input, actual decoded pictures, and VSE re-render samples."""
import csv,json,sys,os,hashlib,statistics
from pathlib import Path
import numpy as np
from PIL import Image
import encode
from cut import shots,F
Q=Path('QA')
def validate_frames():
 encode.conform()
 aggregate=hashlib.sha256()
 for i in range(1,F+1):
  fp=Path(f'Renders/cut/{i:06}.jpg')
  with fp.open('rb')as f:
   data=f.read();assert data[:2]==b'\xff\xd8'and data[-2:]==b'\xff\xd9'
  aggregate.update(data)
  with Image.open(fp)as im:assert im.size==(1920,1080)
 return aggregate.hexdigest()
def verify_master(pre=False):
 res={}
 for i in [24,1441,5186,6127,7675,8236]:
  name=next(n for n,m in shots.items()if m['start']<=i<=m['end'])
  leaf=f"{i-shots[name]['start']+1:04}.jpg"
  a=np.asarray(Image.open(Q/('editor_pre'if pre else 'editor')/f'{i}.png').convert('RGB'),np.int16)
  b=np.asarray(Image.open(Path('Renders')/('pre'if pre else 'grade')/name/leaf).convert('RGB'),np.int16)
  d=abs(a-b)
  res[i]={'shot':name,'local':leaf,'MAE':round(float(d.mean()),5),'max':int(d.max())}
  assert d.mean()<4,(name,res[i])
 return res
def main():
 result={}
 chk=result['graded_frame_stream_sha256']=validate_frames()
 result['editor_vs_grade']=verify_master()
 result['input_from_streamed_export']={}
 for name in ['mp4','webm']:
  log=(Q/f'feed_{name}.log').read_text().splitlines()
  assert log[-1].startswith('DONE')and log[-1].split()[-1]==chk
  assert [int(a.split()[-1])for a in log if a.startswith('FED ')]==[m['end']for m in shots.values()]
  result['input_from_streamed_export'][name]=log[-1].split()[-1]
 a,b=[np.load(Q/(n+'_review')/'reference.npy').astype(np.int16)for n in ['final','alt']]
 assert a.shape==b.shape==(F,27,48)
 d=np.abs(a-b).mean(axis=(1,2))
 result['decoded_full_timeline_48x27_luma_MAE']={'mean':float(d.mean()),'max':float(d.max()),'at':int(d.argmax()+1),'frames_over_4':(np.flatnonzero(d>4)+1).tolist()}
 for m in ['main','alt']:
  scan=json.load(open(Q/('final_review'if m=='main' else 'alt_review')/'scan.json'))
  report=json.load(open(Q/f'{m}_probe.json'))
  video=next(x for x in report['streams']if x['codec_type']=='video')
  snd=json.load(open(Q/f'{m}_audio.json'))
  assert (video['width'],video['height'],video['codec_name'],video['avg_frame_rate'])==(1920,1080,'h264'if m=='main'else 'vp9','30/1')
  assert scan['frames']==F
  assert (snd['channels'],snd['codec'],snd['rate'],snd['default'],snd['clipped'])==(2,'aac'if m=='main'else 'opus','48000',1,0)
  assert min(snd['rms'])>.01
  if m=='main':
   assert snd['profile']=='LC'and float(video['duration'])==278 and int(video['nb_frames'])==F
   assert float(next(x['duration']for x in report['streams'] if x['codec_type']=='audio'))==278
  result[m]={'max_abs_audio_lag_samples':max(abs(k) for t in snd['sync_samples'].values() for k in t['lag']),'min_corr':min(k for t in snd['sync_samples'].values()for k in t['correlation']),'warnings':scan['suspect'],'outliers':scan['cutsWithin']}
 json.dump(result,open(Q/'Crosscheck.json','w'),indent=1)
 print(result,flush=True)
if __name__=='__main__':
 if '--sample'in sys.argv:print(verify_master(True))
 else:main()
