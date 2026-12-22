from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in [390,1200]:
  t=b.new_page(viewport=dict(width=w,height=870))
  t.set_content(next(Path('Sandy-Plains/build').glob('*.html')).read_text())
  t.wait_for_selector('#area h2',timeout=2500)
  for i in [0,1,4,5,9,10,11,7,2,3,8,6]:
   t.locator('#pick button').nth(i).click()
   assert t.locator('#area h2').inner_text()==('Area '+str(i) if i else 'Camp')
   assert t.evaluate('document.body.scrollWidth')<=w
   assert t.evaluate('[...document.images].every(e=>e.complete && e.naturalWidth)')
  print(w,t.locator('section').count(),t.locator('#area').inner_text()[:100])
 b.close()
