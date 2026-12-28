from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage'])
 for width in [1280,380]:
  p=b.new_page(viewport=dict(width=width,height=970))
  errors=[]
  p.on('pageerror',lambda x:errors.append(str(x)))
  p.set_content(Path('Sandy-Plains-v4/build/SandyPlainsV4-Guide.html').read_text())
  print(width,errors,p.evaluate('[document.body.scrollWidth, ...Array.from(document.images,i=>i.naturalWidth)]'))
  assert not errors and p.locator('.hunt').count()==3
  assert p.evaluate('document.body.scrollWidth<=innerWidth && Array.from(document.images).every(x=>x.naturalWidth>0)')
  if width>1000:p.screenshot(path='scratch/sp4/guide.png')
  for idx,a in enumerate([3,8,10]):
   p.locator('.hunt button').nth(idx).click()
   assert p.locator('#area h2').inner_text()==f'Area {a}'
  for i in range(12):
   p.locator('#pick button').nth(i).click()
   assert p.locator('#area h2').inner_text()==(f'Area {i}' if i else 'Camp')
  p.locator('#monster').select_option('1')
  p.locator('#forecast select').select_option('4')
  print(p.locator('#forecast').inner_text())
  assert 'Area 4 · 20%' in p.locator('#forecast').inner_text() and not errors
  p.close()
 b.close()
