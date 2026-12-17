import os,time,json,sys
from pathlib import Path
# Keep the project render queue separate from the thread pool used for screenshots.
sys.path[:]=[entry for entry in sys.path if Path(entry).resolve()!=Path(__file__).resolve().parent]
from playwright.sync_api import sync_playwright
W=Path(__file__).resolve().parents[1]
# Avoid a blocking WSLg Pulse bridge on an unattended host. The analysis tap remains before output.
if os.getenv('AUDIO_TEST_SINK')=='local':
 os.environ['PULSE_SERVER']='unix:'+str(W/'QA/offline-pulse')
 os.environ['ALSA_CONFIG_PATH']=str(W/'Scripts/check-alsa.conf')
else: os.environ.setdefault('PULSE_SERVER','unix:/mnt/wslg/PulseServer')
source=(W/sys.argv[1]).resolve()
mode=sys.argv[2] if len(sys.argv)>2 else 'full'
label=source.name if source.suffix=='.mp3' else source.stem
out=W/'QA'/(label+'-'+mode+'-play.jsonl')
with sync_playwright() as p,out.open('w',buffering=1) as f:
 b=p.chromium.launch(executable_path=str(next(Path('/home/kurisu/.cache/ms-playwright/chromium-1248').glob('*/chrome'))),headless=True,ignore_default_args=['--mute-audio'],args=['--disable-gpu','--allow-file-access-from-files','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
 page=b.new_page(viewport={'width':960,'height':620})
 print(json.dumps(dict(browser=b.version,source=str(source),mode=mode,sink=os.getenv('AUDIO_TEST_SINK','WSLg'))),file=f)
 if source.suffix=='.html':page.goto(source.as_uri())
 else:
  (W/'QA'/('audition-'+label+'.html')).write_text('<body style="background:#141414"><video width="920" id="film" controls src="'+source.as_uri()+'"></video><button id="play">Play</button><script>document.querySelector("#play").onclick=()=>document.querySelector("video").play()</script>')
  page.goto((W/'QA'/('audition-'+label+'.html')).as_uri())
 page.wait_for_function('document.querySelector("video").readyState>=1',timeout=20000)
 page.evaluate("""mute=>{const v=window.v=document.querySelector('video');v.muted=mute; v.volume=.22;const c=window.c=new AudioContext();let s=c.createMediaElementSource(v);const a=window.a=c.createAnalyser();a.fftSize=2048;s.connect(a);a.connect(c.destination);document.addEventListener('click',()=>c.resume(),{once:true,capture:true});window.stats=()=>{let x=new Float32Array(a.fftSize);a.getFloatTimeDomainData(x);let q=v.getVideoPlaybackQuality();return [v.currentTime,v.muted,v.volume,v.paused,v.playbackRate,c.state,Math.sqrt(x.reduce((a,z)=>a+z*z,0)/x.length),q.totalVideoFrames,q.droppedVideoFrames,v.ended]}}""",mode=='silent')
 page.locator('#play').click(timeout=5000)
 start=time.monotonic()
 def sample():
  v=page.evaluate('stats()');print(json.dumps([round(time.monotonic()-start,3),*v]),file=f);return v
 if mode=='spots':
  for pos in [0,85,158,237,257,271,277]:
   page.evaluate('(t)=>v.currentTime=t',pos)
   for _ in range(8):page.wait_for_timeout(240);sample()
   if source.suffix=='.html' and pos in [0,158,237,271]:page.screenshot(path=str(W/'QA'/('local-player-%03d.png'%pos)),full_page=True)
 else:
  duration=page.evaluate('v.duration')
  while time.monotonic()-start<duration+30:
   v=sample()
   if v[-1]:break
   page.wait_for_timeout(470)
  assert v[-1] and abs(v[0]-page.evaluate('v.duration'))<.07,v
 print('played',source.name,mode,'wall',round(time.monotonic()-start,1))
 b.close()
