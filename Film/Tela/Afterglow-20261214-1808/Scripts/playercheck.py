"""Interactive transport QA on loopback, no outbound URLs."""
import os,time,json,sys,math,http.server,threading,contextlib,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
W=Path(__file__).resolve().parents[1]
os.chdir(W)
recorded_browser=Path.home()/'.cache/ms-playwright/chromium-1248/chrome-linux64/chrome'
CHROME=os.environ.get('CHROME_BIN') or (str(recorded_browser) if recorded_browser.is_file() else None)
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  name=self.path.partition('?')[0].lstrip('/')
  if name not in self.server.allowed:
   self.send_error(404);return
  p=self.server.allowed[name];length=p.stat().st_size
  begin=0;end=length-1;rr=self.headers.get('Range')
  if rr:
   a,b=rr.split('=')[-1].split('-');begin=int(a or 0);end=min(int(b or end),end)
  self.send_response(206 if rr else 200)
  self.send_header('Content-Type',{'.html':'text/html; charset=utf-8','.mp4':'video/mp4','.webm':'video/webm','.wav':'audio/wav','.mp3':'audio/mpeg','.m4v':'video/mp4','.png':'image/png'}[p.suffix])
  if rr:self.send_header('Content-Range',f'bytes {begin}-{end}/{length}')
  self.send_header('Accept-Ranges','bytes')
  self.send_header('Content-Length',str(end-begin+1));self.end_headers()
  with contextlib.suppress(ConnectionResetError,BrokenPipeError), p.open('rb') as fp:
   fp.seek(begin)
   while fp.tell()<=end:
    data=fp.read(min(65536,end-fp.tell()+1))
    if not data:break
    self.wfile.write(data)
def openpage(engine):
 browser=engine.chromium.launch(executable_path=CHROME,headless=True,ignore_default_args=['--mute-audio'],args=['--disable-background-networking','--disable-gpu','--disable-component-update','--autoplay-policy=user-gesture-required','--no-first-run'])
 page=browser.new_page(viewport={'width':1280,'height':850})
 print(browser.version,page.evaluate("""()=>['video/mp4; codecs="avc1.640028, mp4a.40.2"','audio/mp4; codecs="mp4a.40.2"','video/webm; codecs="vp9,opus"','audio/wav'].map(s=>[s,document.createElement('video').canPlayType(s)])"""),flush=True)
 return browser,page
meter="""()=>{
 const v=document.querySelector('video')
 const C=new AudioContext({sampleRate:48000})
 const src=C.createMediaElementSource(v),split=C.createChannelSplitter(2)
 src.connect(C.destination)
 src.connect(split)
 let pairs=[0,1].map((i)=>{let a=C.createAnalyser();a.fftSize=4096;split.connect(a,i,0);return a})
 let levels=pairs.map(()=>new Float32Array(4096))
 window.probe={C,log:[],click:false}
 document.addEventListener('click',e=>{C.resume();probe.click=e.isTrusted},true)
 setInterval(()=>{
  let rms=pairs.map((a,i)=>{let ar=levels[i];a.getFloatTimeDomainData(ar);let sq=0;for(const n of ar)sq+=n*n;return Math.round(100*Math.max(-120,10*Math.log10(sq/ar.length)))/100})
  let q=v.getVideoPlaybackQuality()
  probe.log.push([performance.now()/1000,v.currentTime,v.muted,v.volume,v.paused,v.playbackRate,C.state,...rms,q.totalVideoFrames,q.droppedVideoFrames])
 },125)
}"""
strips="""()=>{
 const v=document.querySelector("video")
 const W=256,H=144,cols=5,rows=6,N=cols*rows
 let canvas=document.createElement("canvas")
 canvas.width=W*cols;canvas.height=H*rows
 let ctx=canvas.getContext("2d"),t=.12,j=0
 const stash=()=>probe.strips.push(canvas.toDataURL("image/jpeg",.88).split(",")[1])
 probe.strips=[];probe.times=[]
 probe.done=()=>{if(j%N)stash()}
 const take=(now,frame)=>{
   if(frame.mediaTime>=t){
     let k=j%N
     if(k===0)ctx.clearRect(0,0,canvas.width,canvas.height)
     ctx.drawImage(v,k%cols*W,Math.floor(k/cols)*H,W,H)
     probe.times.push([j,frame.mediaTime,frame.presentedFrames])
     j++;if(j%N===0)stash()
     t=.12+j/3
   }
   v.requestVideoFrameCallback(take)
 }
 v.requestVideoFrameCallback(take)
}"""
def test(file,tag,windows=(),mute=False,source_only=False,button='#go'):
 paths={'Stills/01-Lake-f97.png':W/'Output/Stills/01-Lake-f97.png','Play.html':W/'Output/Play.html','After-the-Signal.mp4':file,'After-the-Signal.webm':W/'Output/After-the-Signal.webm','After-the-Signal.mp3':W/'Output/After-the-Signal.mp3'}
 if source_only:paths['After-the-Signal.mp3']=file
 os.environ.setdefault('PULSE_SERVER','unix:/mnt/wslg/PulseServer')
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);server.allowed={k:p for k,p in paths.items() if p.is_file()}
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sync_playwright() as pw:
  br,page=openpage(pw)
  page.goto(f'http://127.0.0.1:{server.server_port}/Play.html',wait_until='domcontentloaded')
  page.evaluate(meter)
  if '--watch' in sys.argv:page.evaluate(strips)
  if source_only:button='[data-i="2"]'
  if mute:page.evaluate('document.querySelector("video").volume=.0001')
  page.locator(button).click()
  if mute:page.evaluate('document.querySelector("video").muted=true')
  page.wait_for_function("document.querySelector('video').currentTime>0.04",timeout=20000)
  duration=page.evaluate('document.querySelector("video").duration')
  for i,(a,b) in enumerate(windows or [(0,duration)]):
   if a:page.evaluate('n=>{document.querySelector("video").currentTime=n}',a)
   page.wait_for_function('b=>document.querySelector("video").currentTime>=b || document.querySelector("video").ended',arg=min(b,a+.8),timeout=12000)
   if not windows:
    for t in ((2.2,84.6,111.2,156,167.4) if duration>169 else (duration*.5,)):
     page.wait_for_function('t=>document.querySelector("video").currentTime>=t',arg=t,timeout=1000*(t+20))
     page.screenshot(path=f'QA/Checks/{tag}-play-{t:.1f}.jpg',quality=84)
   else:page.screenshot(path=f'QA/Checks/{tag}-window-{i}.jpg',quality=84)
   deadline=time.monotonic()+b-a+25
   while True:
    state=page.evaluate("""()=>{const v=document.querySelector('video');return [v.currentTime,v.ended,v.error?.message,v.readyState,v.networkState,v.paused,v.buffered.length?v.buffered.end(v.buffered.length-1):0,probe.log.at(-1)]}""")
    if state[1] or state[0]>=b:break
    if time.monotonic()>deadline or state[2]:raise ValueError(state)
    if '--trace' in sys.argv:print(state,flush=True)
    page.wait_for_timeout(650)
  page.wait_for_timeout(165)
  info=page.evaluate("""()=>{let v=document.querySelector("video");return {source:v.currentSrc, duration:v.duration, trusted:probe.click, ended:v.ended, muted:v.muted, volume:v.volume, currentTime:v.currentTime, rate:v.playbackRate, sink:probe.C.sinkId||'default',state:probe.C.state,log:probe.log}}""")
  if '--watch' in sys.argv:
   folder=W/'QA/Checks'/tag
   folder.mkdir(exist_ok=True)
   count=page.evaluate('()=>{probe.done();return probe.strips.length}')
   (folder/'presented.json').write_text(json.dumps(page.evaluate('probe.times')))
   for j in range(count):
    (folder/f'{j*10:03d}.jpg').write_bytes(base64.b64decode(page.evaluate('j=>probe.strips[j]',j)))
  info['version']=br.version
  info['columns']=['wall_s','pts_s','muted','volume','paused','speed','context','rms_L_dBFS','rms_R_dBFS','frames','dropped']
  info['windows']=[]
  for a,b in windows or ([(0,4),(82,88),(151,160),(165,169.8)] if duration>169 else [(0,duration)]):
   logs=[r for r in info['log'] if a<=r[1]<=b and not r[4]]
   info['windows'].append(dict(t=[a,b],measurements=len(logs),peak_rms=[max([r[i] for r in logs] or [-120]) for i in (7,8)]))
  (W/'QA/Checks'/f'{tag}-player.json').write_text(json.dumps(info,ensure_ascii=False))
  print({k:v for k,v in info.items() if k not in ['columns','log']},info['log'][-1][-2:],flush=True)
  br.close()
  assert info['trusted'] and info['muted']==mute and info['rate']==1 and (mute or all(min(x['peak_rms'])>-95 for x in info['windows']))
 server.shutdown();server.server_close()
if __name__=='__main__':
 test(Path(sys.argv[1]).resolve(),sys.argv[2],[(.1,4.2),(84,87.6),(155,158.2),(165.8,169.96)] if '--windows' in sys.argv else (), '--mute' in sys.argv,'--audio' in sys.argv,'[data-i="1"]' if '--webm' in sys.argv else '#go')
