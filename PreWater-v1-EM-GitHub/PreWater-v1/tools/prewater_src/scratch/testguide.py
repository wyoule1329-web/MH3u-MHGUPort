from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 for width in [1240,380]:
  p=b.new_page(viewport=dict(width=width,height=900))
  p.set_content(Path('Lucent-v3/build/Lucent-v3-guide.html').read_text())
  assert p.locator('article').count()==28 and p.locator('tbody tr').count()==6
  print(width,p.evaluate('[document.body.scrollWidth, ...Array.from(document.images,i=>i.naturalWidth)]'))
  assert p.evaluate('document.body.scrollWidth<=innerWidth && Array.from(document.images).every(x=>x.naturalWidth===800)')
  for query in ['moonshard','Asterism','lambent','gunlance','']:
   p.locator('#filter').fill(query)
   print(query,p.locator('output').inner_text())
   if query=='Asterism':assert p.locator('article:visible').count()==7
  p.close()
 b.close()
