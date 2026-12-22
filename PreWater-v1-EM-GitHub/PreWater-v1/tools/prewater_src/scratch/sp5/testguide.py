from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage'])
 for width in [1240,380]:
  p=b.new_page(viewport=dict(width=width,height=940));p.set_default_timeout(2000)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content(Path('Sandy-Plains-v5/build/SandyPlainsV5-Guide.html').read_text())
  print(width,errors,p.evaluate('[document.body.scrollWidth, ...Array.from(document.images,i=>i.naturalWidth)]'))
  assert not errors and p.locator('.hunt').count()==15
  assert p.evaluate('document.body.scrollWidth<=innerWidth && Array.from(document.images).every(x=>x.naturalWidth>0)')
  if width>1000:p.screenshot(path='scratch/sp5/guide.png')
  for rank,count in enumerate([15,2,4,1,8]):
   p.locator('#stars button').nth(rank).click()
   assert p.locator('.hunt:visible').count()==count,(rank,p.locator('.hunt:visible').count())
  p.locator('#stars button').first.click()
  p.evaluate('''()=>{for(const card of document.querySelectorAll('.hunt button')){
   card.click()
   if(!card.textContent.includes(document.querySelector('#area h2').textContent))throw 'bad jump'
   for(const btn of document.querySelectorAll('#pick button')){
    btn.click()
    const sel=document.querySelector('#forecast select')
    if(sel)for(const opt of sel.options){sel.value=opt.value;sel.onchange()}
   }
  }}''')
  assert not errors,errors
  print('15 hunts, all rooms and all previous-area conditions checked.')
  p.close()
 b.close()
