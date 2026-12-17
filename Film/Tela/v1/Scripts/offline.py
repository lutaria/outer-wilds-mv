"""Check the exact local file:// entry, including click, retaining position and unmuting."""
from playercheck import *
def entry():
 with sync_playwright() as pw:
  browser,page=openpage(pw)
  page.goto((W/'Output/Play.html').as_uri(),wait_until='domcontentloaded')
  page.evaluate("window.wasClick=false; document.addEventListener('click',e=>window.wasClick=e.isTrusted,true)")
  report=[]
  for j,(button,suffix) in enumerate([('#go','mp4'),('[data-i="1"]','webm'),('[data-i="2"]','mp3'),('[data-i="0"]','mp4')]):
   pos=page.evaluate('document.querySelector("video").currentTime')
   page.locator(button).click()
   page.wait_for_function("""v0=>{let v=document.querySelector('video');return !v.paused && !v.muted && v.currentTime>=v0+2.25}""",arg=pos,timeout=16000)
   s=page.evaluate("""()=>{let v=document.querySelector("video");return {source:v.currentSrc,clicked:wasClick,now:v.currentTime,muted:v.muted,volume:v.volume,rate:v.playbackRate,error:v.error?.message,network:v.networkState}}""")
   assert s['clicked'] and s['source'].startswith('file:') and s['source'].endswith('.'+suffix) and s['volume']>0 and not s['muted'] and s['rate']==1
   report.append(dict(fromTime=pos,**s))
   page.screenshot(path=f'QA/Checks/offline-{j}.jpg',quality=85)
  page.locator('#go').click();assert page.evaluate('document.querySelector("video").paused')
  page.evaluate('document.querySelector("video").muted=true')
  page.locator('#go').click();page.wait_for_function('()=>{let v=document.querySelector("video");return !v.paused && !v.muted}')
  Path('QA/Checks/offline-switches.json').write_text(json.dumps(dict(browser=browser.version,tests=report,unmute=True),ensure_ascii=False,indent=2))
  print('PASS',report,flush=True);browser.close()
if __name__=='__main__':entry()
