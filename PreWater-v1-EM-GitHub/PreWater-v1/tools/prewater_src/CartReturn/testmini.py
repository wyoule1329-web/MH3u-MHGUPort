from playwright.sync_api import sync_playwright
import os,io,base64,zipfile,pathlib
from pathlib import Path
with zipfile.ZipFile('CampReturns-V5-Mini.zip')as z:
 assert z.testzip() is None and z.read('CampReturns-V5-Mini.html')==Path('CampReturns-V5-Mini.html').read_bytes()
with sync_playwright() as pw, zipfile.ZipFile('CampReturns-RestoreV4.zip')as src,zipfile.ZipFile('CampReturns-V5.zip')as target:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--disk-cache-size=1','--disable-background-networking'])
 page=browser.new_page()
 page.on('pageerror',lambda error: print(error,flush=True))
 page.route("http://localhost:3307/", lambda r:r.fulfill(content_type="text/html",body=Path("CampReturns-V5-Mini.html").read_text()))
 page.goto("http://localhost:3307/")
 page.evaluate("""() => {window.URL.createObjectURL=(b)=>{window.testBlob=b;return '#saved'};HTMLAnchorElement.prototype.click=function(){window.testName=this.download}}""")
 def choose(flist):
  page.set_input_files('input',flist)
  while page.is_disabled('#reset'):page.wait_for_timeout(100)
  print(page.locator('#status').inner_text(),flush=True)
 def check(want):
  page.click('#save')
  size=page.evaluate('window.testBlob.size')
  blob=io.BytesIO()
  for start in range(0,size,1024*1024):
   b=page.evaluate("""async o=>{const bytes=new Uint8Array(await window.testBlob.slice(o,o+1048576).arrayBuffer());let a='';for(let i=0;i<bytes.length;i+=16384)a+=String.fromCharCode(...bytes.subarray(i,i+16384));return btoa(a)}""",start)
   blob.write(base64.b64decode(b))
  with zipfile.ZipFile(blob)as z:
   assert z.namelist()==want and z.testzip() is None and all(z.read(p)==target.read(p)for p in want)
  print(page.evaluate('window.testName'),size,'bytes validated',flush=True)
 def item(n,data):
  return dict(name=Path(n).name,mimeType='application/octet-stream',buffer=data)
 names=target.namelist()
 choose([item(names[0],b'invalid')]);assert page.is_disabled('#save')
 choose([item(names[0],src.read(names[0]))]);check(names[:1])
 choose([item(n,src.read(n))for n in names[::-1]]);check(names)
 browser.close()
