from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json,sys,glob
pre='--sample'in sys.argv;dest=Path('QA/entry_pre' if pre else 'QA/entry');dest.mkdir(exist_ok=True)
bin=os.environ.get('CHROME') or next(iter(glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-1248/*/chrome'))),None)
with sync_playwright()as pw:
 browser=pw.chromium.launch(executable_path=bin,headless=True,ignore_default_args=['--mute-audio'],args=['--no-sandbox','--allow-file-access-from-files','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1280,'height':1090})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('Output/Play.html').resolve().as_uri())
 if pre:page.evaluate('v.src="../QA/Previs.mp4"')
 page.wait_for_function('v.readyState>0')
 page.screenshot(path=str(dest/'home.jpg'),quality=91)
 page.locator('summary').first.click()
 assert page.locator('#parts button').count()==9
 page.set_viewport_size({'width':390,'height':890})
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 page.screenshot(path=str(dest/'phone.jpg'),quality=90,full_page=True)
 page.set_viewport_size({'width':1280,'height':1090})
 logs=[]
 for i,start in enumerate([0,20,55,75,102,123.5,139,187,218]):
  page.locator('#parts button').nth(i).click()
  page.wait_for_function('t=>!v.paused && !v.seeking && v.currentTime>=t && v.currentTime<t+1 && v.readyState>=2',arg=start,timeout=5000)
  logs.append(page.evaluate('({src:v.currentSrc,t:v.currentTime,playing:!v.paused,muted:v.muted,volume:v.volume})'))
 page.locator('#play').click();assert page.evaluate('v.paused')
 if not pre:
  for new in ['out-wilds-mv-v2.webm','out-wilds-mv-v2.mp4']:
   page.select_option('#version',new)
   page.wait_for_function('name=>v.currentSrc.endsWith(name) && !v.seeking && v.currentTime>217 && v.readyState>=1',arg=new)
   page.locator('#play').click()
   page.wait_for_function('!v.paused && v.currentTime>218.3')
   logs.append(page.evaluate('({src:v.currentSrc,t:v.currentTime,playing:!v.paused,muted:v.muted,volume:v.volume})'))
   page.locator('#play').click()
 page.locator('summary').last.click()
 page.evaluate('a.play()')
 page.wait_for_function('a.currentTime>.5 && !a.paused && v.paused')
 mp3=page.evaluate('({src:a.currentSrc,t:a.currentTime,playing:!a.paused,muted:a.muted,volume:a.volume})')
 page.locator('#play').click();page.wait_for_function('!v.paused && a.paused')
 assert not errors and not any(x['muted'] or not x['playing']for x in logs)
 json.dump({'browser':browser.version,'chapters_and_switches':logs,'mp3':mp3,'script_errors':errors},open(dest/'navigation.json','w'),indent=1)
 print('ENTRY CHECK',len(logs),mp3,errors);browser.close()
