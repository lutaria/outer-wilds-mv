import sys,time,os,json,glob,math,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
from cut import shots
D=Path.cwd();mode=sys.argv[1];dest=D/'QA'/('player_'+mode);dest.mkdir(exist_ok=True)
browserfile=os.environ.get('CHROME') or next(iter(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-1248/*/chrome'))),None)
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=browserfile,headless=True,ignore_default_args=['--mute-audio'],args=['--no-sandbox','--allow-file-access-from-files','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'])
 p=b.new_page(viewport={'width':1100,'height':870});p.on('console',lambda x:print(x.text[:160],flush=True))
 p.goto((D/'Output/Play.html').as_uri())
 if mode.startswith('pre'):p.evaluate('v.src="../QA/Previs.mp4"')
 elif mode.startswith('silent'):p.evaluate("play.addEventListener('click',()=>v.muted=true)")
 elif mode.startswith('alt'):p.select_option('#version','out-wilds-mv-v2.webm')
 p.wait_for_function('v.readyState>0',timeout=10000)
 p.evaluate('''() => {
 const c=new AudioContext(),node=c.createMediaElementSource(v),sp=c.createChannelSplitter(2);
 node.connect(c.destination);node.connect(sp);
 const taps=[0,1].map(i=>{const a=c.createAnalyser();a.fftSize=4096;sp.connect(a,i);return a});
 window.logs=[];window.stat=()=>({t:v.currentTime,muted:v.muted,volume:v.volume,rate:v.playbackRate,paused:v.paused,ctx:c.state,ended:v.ended,quality:{total:v.getVideoPlaybackQuality().totalVideoFrames,dropped:v.getVideoPlaybackQuality().droppedVideoFrames,corrupted:v.getVideoPlaybackQuality().corruptedVideoFrames},src:v.currentSrc,level:taps.map(a=>{let b=new Float32Array(a.fftSize);a.getFloatTimeDomainData(b);return Math.sqrt(b.reduce((x,y)=>x+y*y,0)/b.length)})});
 play.addEventListener('click',()=>c.resume());setInterval(()=>logs.push(stat()),100);
 }''')
 # Keep a low-resolution record of the images actually presented to the browser.
 # Each four-row page covers ten seconds. Use it to check action without sound.
 capture=mode.startswith(('silent','pre3','main'))
 if capture:
  p.evaluate("""() => {
   const page=document.createElement('canvas');page.width=1600;page.height=360;
   const g=page.getContext('2d',{alpha:false});let last=-1,cur=0;
   window.filmstrip=[];window.drawTimes=[];
   window.flushpage=()=>{if(last>=0){filmstrip.push([cur,page.toDataURL('image/jpeg',.84)]);g.clearRect(0,0,1600,360)}};
   function record(t,meta){
    const idx=Math.floor(meta.mediaTime*4),k=idx%40;
    if(idx>last){if(Math.floor(idx/40)>cur){flushpage();cur=Math.floor(idx/40)}
     g.drawImage(v,(k%10)*160,Math.floor(k/10)*90,160,90);
     last=idx;drawTimes.push([idx,meta.mediaTime,meta.presentedFrames]);}
    v.requestVideoFrameCallback(record)
   }
   v.requestVideoFrameCallback(record)
  }""")
 def collect():
  if capture:
   for pg,data in p.evaluate('filmstrip.splice(0)'):
    (dest/f'motion_{pg:02}.jpg').write_bytes(base64.b64decode(data.split(',',1)[1]))
 print(b.version,browserfile,flush=True)
 only=mode.startswith(('alt','test','probe')) or len(sys.argv)>2
 windows=([(.3,3.5),(135,138),(161,164),(246,249),(272,277.91)] if len(sys.argv)==2 else [tuple(map(float,x.split('-')))for x in sys.argv[2:]])if only else [(0,277.99)]
 allstats=[];ts=time.monotonic()
 for start,end in windows:
  if start:p.evaluate('(t)=>v.currentTime=t',start)
  p.locator('#play').click()
  if mode.startswith('silent'):p.evaluate('v.muted=true')
  p.wait_for_function('!v.paused && v.readyState>=2',timeout=15000)
  last=-1;timer=time.monotonic();shown=set()
  while True:
   time.sleep(.35)
   st=p.evaluate('stat()');t=st['t'];id=next((s['id']for s in shots.values()if t<s['end']/30),'72')
   if (only and t>=end) or st['ended']:break
   if int(t)//10!=last:
    collect();last=int(t)//10;print('Playback',round(t,3),st['level'],st['muted'],st['ctx'],flush=True)
   if id not in shown and (only or id in ['01','15','28','41','51','54','69','72']):
    p.screenshot(path=str(dest/f'{id}_{t:.1f}.jpg'),quality=78);shown.add(id)
   if time.monotonic()-timer>end-start+35:raise RuntimeError(str(st))
  p.evaluate('v.pause()');print(st,flush=True);allstats.extend(p.evaluate('logs.splice(0)'))
  json.dump({'player':b.version,'binary':browserfile,'seconds':time.monotonic()-ts,'windows':windows,'last':st,'samples':allstats},open(dest/'playback.json','w'),ensure_ascii=False)
 if capture:
  p.evaluate('flushpage()');collect();json.dump(p.evaluate('drawTimes'),open(dest/'samples4Hz.json','w'))
 b.close()
