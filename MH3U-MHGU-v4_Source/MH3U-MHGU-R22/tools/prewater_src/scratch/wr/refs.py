from m import *
class Merge:
 def namelist(self):
  return list(dict.fromkeys(p for a in z[::-1]for p in a.namelist()))
 def read(self,n):return get(n[len(ROOT):])
def gear():return f.Data(Merge(),gu,CAFE)
if __name__=='__main__':
 d=gear()
 print('pool',d.pool,len(d.existing('itemData')),len(d.existing('armorSeriesData')))
 for key,rows in d.text[0].items():
  if 'Exp' in key or 'Detail' in key:continue
  hits=[(i,s) for i,s in enumerate(rows) if any(a in s.lower() for a in ['wroggi','p. ludroth','ludroth z','ludroth u','purp. lud','p.lud','p. lud','tox','poison','venom','spongy','ludroth x','p sponge']) and len(s)<28]
  if hits and key not in ('Leg','Waist','Arm','Body'):print(key,hits[:40])
 for n,t,b in arc((gu/'eng/arc/resident_eng.arc').read_bytes()):
  if b'Misty Peaks\0' in b:print(n,[(i,x) for i,x in enumerate(b[-f.u(b,32):].split(b'\0'))if i<16])
