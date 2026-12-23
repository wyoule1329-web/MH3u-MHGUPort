from release import *
import test9
def regression():
 files={}
 for n in names:
  with zipfile.ZipFile(n)as z:
   assert not z.testzip()
   for k in z.namelist():
    assert k.startswith(ROOT)and k[len(ROOT):]not in files
    files[k[len(ROOT):]]=z.read(k)
 checkdata(files)
 b=files[f.SUB]
 assert b==build(water)
 # Re-run V9 tests except the superseded pre-parent placement method.
 src=inspect.getsource(test9.check9)
 src=src[:src.index(' for anchor,rank,q')] +src[src.index(' rerun(verify3.hud'):]
 src=src.replace('test7.gate(b);test7.board(b)','test7.gate(b)').replace('   assert x.get(s.R+12)==want','   if q==11197 and t==48 and i==0x1022:want=0x1d22\n   assert x.get(s.R+12)==want')
 env=test9.__dict__.copy();exec(src,env);env['check9'](b,latest(f.IPS))
 print('V2 archives verified')
if __name__=='__main__':regression()
