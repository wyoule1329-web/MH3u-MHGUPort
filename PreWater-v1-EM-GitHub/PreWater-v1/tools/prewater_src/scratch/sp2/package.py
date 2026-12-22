import zipfile,hashlib,base64,io,re,subprocess,json
from pathlib import Path
from PIL import Image
b=Path('Sandy-Plains-v2/build')
public=Path('shared/downloads')
prefix='Sandy-Plains-G1-v2-'
update=b/(prefix+'update.zip');tools=b/(prefix+'tools.zip');guide=b/(prefix+'guide.html')
html=guide.read_text()
assert not re.search('@[A-Za-z0-9]+@',html)
js=html.split('<script>')[1].split('</script>')[0]
subprocess.run(['node','--check'],input=js.encode(),check=True)
data=json.loads(js.split('const rooms=')[1].split(',q=id=>')[0])
assert len(data)==12 and data[3]['edges']==[2,4] and sum(len(d['edges']) for d in data)==39
images=re.findall('data:image/\\w+;base64,([A-Za-z0-9+/=]+)',html)
assert len(images)==19
for im in images:Image.open(io.BytesIO(base64.b64decode(im))).verify()
with zipfile.ZipFile(public/'Sandy-Plains-G1-update.zip') as old,zipfile.ZipFile(update) as z:
 assert z.testzip()==old.testzip()==None and set(z.namelist())==set(old.namelist())
 changes=[k for k in z.namelist() if z.read(k)!=old.read(k)]
 assert len(changes)==98 and all('m40' in k or k.endswith('exefs/subsdk1') for k in changes)
 assert all(k.startswith('MHGU Definitive Edition-MH3uPort/') and '..' not in k for k in z.namelist())
 (b/'changed-from-v1.txt').write_text('\n'.join(changes)+'\n')
def fingerprint(p):return hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name
with zipfile.ZipFile(tools,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for f in sorted(Path('Sandy-Plains-v2/src').iterdir()):
  if f.is_file():z.write(f,'src/'+f.name)
 for n in ['a','04','07','11','3to2','3to4']:z.write('scratch/sp2/v'+n+'.png')
 for name in ['validation.txt','new-files.txt','changed-from-v1.txt']:z.write(b/name,name)
 z.writestr('SHA256SUMS.txt','\n'.join(fingerprint(p) for p in [update,guide,public/'Sandy-Plains-G1-update.zip'])+'\n')
with zipfile.ZipFile(tools) as z:assert z.testzip()==None
for p in [update,guide,tools]:
 d=public/p.name
 if not d.exists():d.hardlink_to(p)
 assert p.samefile(d)
 print(fingerprint(d))
