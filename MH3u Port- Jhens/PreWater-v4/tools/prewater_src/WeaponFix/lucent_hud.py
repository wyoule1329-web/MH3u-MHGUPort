"""Scope the extra Nargacuga target sprite to Lucent's Tower 3 quest."""
from wbase import *
import test9,verify3
QUEST=11369
CELL=37
ICON=196+CELL
def patch():
 b=bytearray(snapshot(f.SUB))
 assert b[:4]==b'NSO0' and f.u(b,12)==0
 assert f.u(b,0x10)==256 and f.u(b,0x14)==0 and f.u(b,0x18)>=0x183000
 # Existing Green/Steel branch already guards sprite type, atlas IDs and live quest ID.
 # Before entering it r0 contains the active quest and r4 points at the sprite arguments.
 site=0x180afc; extra=0x182f00
 code=asm(extra,f"""ldr r1,[r4,#12]
         movw r2,#{QUEST}
         cmp r0,r2
         cmpeq r1,#31
         moveq r1,#{ICON}
         beq 0x180b20
         b 0x180b00""")
 assert b[256+site:256+site+4]==asm(site,'ldr r1,[r4,#12]')
 assert b[256+extra:256+extra+len(code)]==bytes(len(code))
 b[256+site:256+site+4]=asm(site,f'b {extra}')
 b[256+extra:256+extra+len(code)]=code
 for j in range(3):
  start,_,n=struct.unpack_from('<III',b,16+16*j);off=0xa0+j*32
  if any(b[off:off+32]):b[off:off+32]=hashlib.sha256(b[start:start+n]).digest()
 return bytes(b)
def check(b):
 assert s.Sim(b).table()==s.Sim(snapshot(f.SUB)).table()
 ext=snapshot(NX+'loc/quest/questData/questData_0011369.ext')
 assert ext==arows(NX+'loc/arc/quest/q0011369.arc')[-1][2]
 assert f.u(ext,12)==QUEST and ext[100]==37 and ext[214]==200+CELL
 for res,size in [('hd',144),('sd',72)]:
  path=NX+'mhgu_de/micon_'+res+'.tex'
  def tile(img,i):
   a=teximg(img)
   return a[i//7*size:(i//7+1)*size,i%7*size:(i%7+1)*size]
  orig=tile(package(1).read(ROOT+path),CELL)
  icon=tile(snapshot(path),CELL)
  assert (icon==orig).all() and (icon[:,:,3]>127).mean()>.35
  assert not (icon==tile(snapshot(path),43)).all()
 cases={(11369,31):233,(11293,36):238,(11294,31):239,(11251,42):240,(11252,123):241,(11252,125):241,(11276,228):234,(11277,39):235}
 # Run the production ARM handler, including the DE atlas copy code, with the
 # previous release's two mocked GU resource services.
 test9.rerun(verify3.hud,[
 ('0,39,40,228,234,235,244','0,30,31,32,36,37,39,40,41,42,123,124,125,228,233,234,235,238,239,240,241,244'),
 ('HUNT,PEAK,11201','HUNT,PEAK,11251,11252,11293,11294,11368,11369,11370,11201'),
 ('{(HUNT,228):234,(PEAK,39):235}',repr(cases)),
 ('[(HUNT,228,234),(PEAK,39,235)]',repr([(q,k,v)for (q,k),v in cases.items()]+[(11369,36,36),(11294,233,233),(11156,31,31)])),
 ('and both live','and 11 live')],{},b)
if __name__=='__main__':check(patch())
