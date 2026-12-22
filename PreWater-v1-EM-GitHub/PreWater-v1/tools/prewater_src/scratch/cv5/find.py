from fields import *
import re
base=Path('Lucent-v5/build/MH3U-Port-Lucent-v5.zip')
Z=zipfile.ZipFile(base)
def read(n):return Z.read(ROOT+NX+n)
def names():
 b=next(d for n,t,d in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc') if n.endswith('/Monster_eng'))
 return [p.decode() for p in b[-struct.unpack_from('>I',b,32)[0]:].split(b'\0')]
def mapindex(b):
 return [struct.unpack_from('>4I',b,i) for i in range(16,16+int.from_bytes(b[8:12],'big')*16,16)]
if __name__=='__main__':
 print('DE',' '.join(n.split('/')[-1].split('.')[0] for n in Z.namelist() if 'mhgu_de/' in n and n.endswith('.bin')))
 ns=names()
 for x in sorted((CAFE/'arc/enemy').glob('em???.arc')):
  m=int(x.stem[2:])
  for n,t,b in cafe_arc(x):
   if t==0x3bfedd61:
    for a,c,o,y in mapindex(b):
     if a==5:print(m,ns[m],c-1, [DISPLAY[int.from_bytes(b[o+i*16:o+4+i*16],'big')] for i in range(c-1)])
 for x in sorted((CAFE/'quest/us').glob('*.quest')):
  b=x.read_bytes()
  if b'Volcano' in b[:250]:print(x.stem,b[12:100].replace(b'\x00',b' ')[:70])
 print([n[len(ROOT+NX):] for n in Z.namelist() if ('/gui/' in n or 'resident' in n or '/UI/' in n) and ('/eng/' in n or '/loc/' in n)][:50])
