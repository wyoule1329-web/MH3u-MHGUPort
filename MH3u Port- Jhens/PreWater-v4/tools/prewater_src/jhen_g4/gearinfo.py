from nxmodel import *
from data import db,sections
def wtable(n,kind):
 x=P(f'gu/table/weapon{n:02}{kind}Data.w{n:02}d').read_bytes();ct=up('<I',x,4)[0];sz=(len(x)-8)//ct
 assert len(x)==8+ct*sz
 return [x[8+i*sz:8+(i+1)*sz]for i in range(ct)]
def msg(n):return gmd(P(f'gu/eng/table/weapon{n:02}MsgData_eng.gmd').read_bytes())
pwl={int(k[-2:]):d for k,t,d in read(P('gu/loc/arc/resident.arc').read_bytes())[1] if '\\pwl\\pl_w' in k}
hspec=[(1,46,63),(4,34,28)]
spec=[(1,14,14),(2,13,45),(4,6,27),(7,6,49),(8,4,47),(9,11,20),(10,11,36)]
