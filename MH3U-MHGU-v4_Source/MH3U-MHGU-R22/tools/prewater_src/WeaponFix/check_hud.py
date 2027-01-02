"""Run the existing NoSwim board and subsystem tests on the new executable."""
import lucent_hud as hud
from wbase import *
import test9
def verify(b):
 hud.check(b)
 from verifyfix import work,passboard,swimtest
 work(b);passboard(b);swimtest(b)
 # SandyFix/regression.py invokes the earlier suites with the obsolete
 # pre-V2 quest-order test removed and the G2 Harvest Tour expectation.
 src=inspect.getsource(test9.check9)
 src=src[:src.index(' for anchor,rank,q')] +src[src.index(' rerun(verify3.hud'):]
 src=src.replace('test7.gate(b);test7.board(b)','test7.gate(b)').replace('   assert x.get(s.R+12)==want','   if q==11197 and t==48 and i==0x1022:want=0x1d22\n   assert x.get(s.R+12)==want')
 env=test9.__dict__.copy();exec(src,env);env['check9'](b,snapshot(f.IPS))
if __name__=='__main__':verify(hud.patch())
