"""Verify presentation timestamps as integers and PNGs against frame-number decoding."""
from timeline import *
import hashlib,re,subprocess as sp
def frames():
 film='Output/After-the-Signal.mp4'
 check=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,duration','-of','json',film])
 packets=json.loads(check)['packets']
 assert sorted(int(p['pts']) for p in packets)==list(range(0,5100000,1000))
 assert all(int(p['duration'])==1000 for p in packets)
 photos=sorted(Path('Output/Stills').glob('*.png'))
 nums=[int(re.search(r'-f([0-9]+)\.png',p.name)[1]) for p in photos]
 assert len(nums)==len(set(nums)) and nums==sorted(nums)
 sel="select='"+'+'.join('eq(n,'+str(n-1)+')' for n in nums)+"',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
 opts=['ffmpeg','-v','error','-nostdin','-xerror','-threads','3','-filter_threads','2']
 raw=['-map','0:v:0','-pix_fmt','rgb24','-c:v','rawvideo','-threads:v','1','-fps_mode','passthrough','-f','rawvideo','-']
 pipe=sp.Popen([*opts,'-i',film,'-vf',sel,*raw],stdout=sp.PIPE)
 evidence=[]
 for pic,n in zip(photos,nums):
  a=pipe.stdout.read(1920*1080*3);b=sp.check_output([*opts,'-i',str(pic),*raw])
  assert len(a)==len(b)==6220800
  evidence.append(dict(png=str(pic),frame=n,tc=tc(n-1),exact=a==b,master_rgb_sha256=hashlib.sha256(a).hexdigest(),still_rgb_sha256=hashlib.sha256(b).hexdigest()))
 assert not pipe.stdout.read() and pipe.wait()==0
 savecsv('QA/Checks/Stills.csv',evidence)
 print('5100 video packets, exact PTS = (frame-1)*1000, duration = 1000 each.')
 print(len(nums),'tested. Mismatched RGB:',[v['frame'] for v in evidence if not v['exact']])
 assert all(v['exact'] for v in evidence)
if __name__=='__main__':frames()
