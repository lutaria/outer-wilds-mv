from pathlib import Path
import os,sys,subprocess,time,shutil,json
from cut import F,shots
from queue_render import valid
dest=Path('Output');fin=Path('Renders/cut');fin.mkdir(exist_ok=True)
# Stable relative links in cut order, with no second copy of the images.
def conform():
 cnt=0
 for n,s in shots.items():
  assert valid(n,'grade'),n
  assert s['start']==cnt+1
  for j in range(1,s['n']+1):
   cnt+=1;file=fin/f'{cnt:06}.jpg';src=Path(f'../grade/{n}/{j:04}.jpg')
   if not file.is_symlink():file.symlink_to(src)
   assert os.readlink(file)==str(src) and file.is_file()
 assert cnt==F and len(list(fin.glob('*.jpg')))==F
def cmd(args):print(' '.join(args),flush=True);subprocess.run(args,check=True)
def export(mode):
 ff=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y']
 meta=['-metadata','title=信号抵达之后','-metadata','artist=Return Wave • Outer Wilds fan film','-metadata','comment=Non-commercial fan film. Mobius Digital / Andrew Prahlow / MikoWorks • https://www.youtube.com/@miko-works']
 if mode=='audio':
  cmd(ff+['-i','Audio/Answer.wav','-c:a','libmp3lame','-b:a','320k','-ar','48000','-ac','2']+meta+['Output/out-wilds-mv-v2.mp3']);return
 inp=['-framerate','30','-start_number','1','-f','image2','-i','Renders/cut/%06d.jpg','-i','Audio/Answer.wav','-map','0:v:0','-map','1:a:0','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p,setsar=1','-r','30','-fps_mode','cfr','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-ar','48000','-ac','2','-disposition:a:0','default','-metadata:s:a:0','title=Original mix • stereo']
 if mode=='main':
  cmd(ff+inp+['-c:v','libx264','-threads','12','-preset','medium','-crf','15','-profile:v','high','-level:v','4.2','-g','120','-c:a','aac','-profile:a','aac_low','-b:a','320k','-movflags','+faststart','-video_track_timescale','90000']+meta+['Output/out-wilds-mv-v2.mp4'])
 if mode=='alt':
  cmd(ff+inp+['-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','5','-b:v','0','-crf','22','-row-mt','1','-tile-columns','2','-g','120','-threads','10','-c:a','libopus','-b:a','224k']+meta+['Output/out-wilds-mv-v2.webm'])
if __name__=='__main__':
 modes=sys.argv[1:]or ['audio','main','alt']
 if modes!=['audio']:conform()
 for key in modes:
  t=time.monotonic();export(key);print(key,round(time.monotonic()-t,2),flush=True)
