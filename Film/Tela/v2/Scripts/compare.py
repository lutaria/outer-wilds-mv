"""Decode raw video only, play original speed with each seed in its own row and record the playback."""
from inspect_takes import *
from playwright.sync_api import sync_playwright
def compare(shots):
 takes=collect(shots);(Q/'Takes').mkdir(exist_ok=True)
 rev=os.environ.get('CHECK_REVISION')
 if rev:takes=[r for r in takes if ('v'+rev+'_') in r['id']]
 name=shots[0]+'-'+shots[-1]+('-v'+rev if rev else '')
 compare_path=Q/'Takes'/(name+'-compare.mp4')
 sequence=[]
 for s in shots:
  ids=[r for r in takes if r['shot']==s];assert len(ids)>=2
  sequence.append(ids[-2:])
 out=sp.Popen(['ffmpeg','-nostdin','-hide_banner','-v','error','-y','-f','rawvideo','-s','832x960','-r','24','-pix_fmt','bgr24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(compare_path)],stdin=sp.PIPE)
 for pair in sequence:
  a,b=[readframes(W/t['raw']) for t in pair];assert len(a)==len(b)==120
  for i in range(120):out.stdin.write(np.vstack([a[i],b[i]]).tobytes())
  del a,b
 out.stdin.close();assert out.wait()==0
 pagefile=Q/'Takes'/(name+'.html')
 pagefile.write_text('<body style="background:#111"><video src="'+compare_path.name+'" width="748" muted controls></video><button onclick="document.querySelector(\'video\').play()">Play</button></body>')
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=str(next(Path('/home/kurisu/.cache/ms-playwright/chromium-1248').glob('*/chrome'))),args=['--disable-gpu','--allow-file-access-from-files','--disable-renderer-backgrounding'])
  page=b.new_page(viewport={'width':1000,'height':1000})
  page.goto(pagefile.as_uri());page.locator('button').click();start=time.monotonic()
  with open(Q/'Takes'/(name+'-normal.jsonl'),'w',buffering=1) as f:
   print(json.dumps([[t['id'] for t in x] for x in sequence]),file=f)
   while time.monotonic()-start<len(shots)*5+15:
    z=page.evaluate('''()=>{let v=document.querySelector('video'),q=v.getVideoPlaybackQuality();return [v.currentTime,v.playbackRate,q.totalVideoFrames,q.droppedVideoFrames,v.ended]}''')
    print(json.dumps(z),file=f)
    if z[-1]:break
    page.wait_for_timeout(240)
  print(name,b.version,'1x playback',z);assert z[-1];b.close()
if __name__=='__main__':compare(sys.argv[1:])
