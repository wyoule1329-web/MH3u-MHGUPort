from test8 import *
from pathlib import Path
import inspect
OUTPUT=['SteelGreen-V3-1-Core.zip','SteelGreen-V3-2-Steel.zip','SteelGreen-V3-3-Green.zip']
def package():
 before=unpack();before[f.SUB]=v2
 def publish(zname,name,blob):
  zpath=Path(zname)
  ship.write(zpath,{name:blob})
  zpath.chmod(0o644)
 publish(OUTPUT[0],f.SUB,module8())
 for n,h in enumerate(HOSTS):
  publish(OUTPUT[n+1],actorfile(h),build(h))
 after=before.copy()
 for n in OUTPUT:
  with zipfile.ZipFile(n) as z:
   assert not z.testzip()
   for path in z.namelist():
    assert path.startswith(ROOT)
    after[path[len(ROOT):]]=z.read(path)
 assert {k for k in after if after[k]!=before[k]}=={f.SUB,actorfile(45),actorfile(37)}
 assert before[f.IPS]==after[f.IPS]
 run(after[f.SUB])
 for h in HOSTS:assets(h,after[actorfile(h)])
 # The two extra sets of private resources live after the unchanged native
 # manifest. Retest all pre-existing fields, including the new private hit.
 a=inspect.getsource(test7.assets6.verify)
 a=a.replace('==[(n,t) for n,t,b in src]','[:len(src)]==[(n,t) for n,t,b in src]').replace('fetch(\'_00_hitdata\')[27]','next(d for n,t,d in act if n.endswith(\'em037_12_00_hitdata\'))[27]')
 scope=dict(test7.assets6.verify.__globals__);exec(a,scope)
 scope2=dict(test7.verify.__globals__);scope2.update(unpack=lambda:after.copy(),verifymerged=scope['verify'])
 exec(inspect.getsource(test7.verify).replace('assets6.verify(files)','verifymerged(files)'),scope2)
 scope2['verify'](after[f.SUB])
 sums=Path('SteelGreen-V3-SHA256.txt')
 sums.write_text(''.join(sha256(Path(n).read_bytes()).hexdigest()+'  '+n+'\n' for n in OUTPUT));sums.chmod(0o644)
 print('Merged V2 -> V3 exact changes:',[n for n in after if after[n]!=before[n]])
if __name__=='__main__':package()
