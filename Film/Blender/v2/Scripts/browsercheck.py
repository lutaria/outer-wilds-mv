from playwright.sync_api import sync_playwright
import glob
with sync_playwright()as a:
 for x in glob.glob('/home/kurisu/.cache/ms-playwright/chromium-[0-9]*/*/chrome'):
  try:
   b=a.chromium.launch(executable_path=x,headless=True,args=['--no-sandbox']);print(x,b.version,b.new_page().evaluate("""document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028, mp4a.40.2"')"""));b.close()
  except Exception as e:print(str(e)[:400])
