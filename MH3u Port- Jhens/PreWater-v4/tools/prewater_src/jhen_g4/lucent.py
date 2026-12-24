"""Patch the actual Eclipse family in the original Tundra records."""
from mod import *
from catalog import tables,sections
from info import parts
def lucent_ids():
 families={}
 for n in range(15):
  names=dict(parts('GMD/weapon%02dMsgData'%n))
  for i,d in parts('table'+chr(92)+'weaponCreateW%02d'%n):
   if any(up('<H',d,p)[0]in range(3258,3264)for p in (6,10,14,18)):
    weapon=up('<H',d,2)[0]
    assert names[weapon*6].startswith('Eclipse ')
    families[n,weapon]=names[weapon*6]
  for num,name in names.items():
   if num%6==0 and name.endswith("'s Asterism"):
    assert (n,num//6-1) in families
    families[n,num//6]=name
 assert len(families)==18
 return families
def adjust(data,report=False):
 families=lucent_ids();touched=set();result=bytearray(data)
 for j,(tag,d)in enumerate(sections(data)):
  if tag!='TBLA':continue
  off=up('<I',data,36+j*12)[0];assert data[off:off+len(d)]==d
  for i in range(up('<I',d)[0]):
   r=4+i*40
   k=up('<I',d,r)[0];p=d[k:d.index(0,k)].decode()
   if not p.startswith('table'+chr(92)+'weapon') or not p.endswith('BaseData'):continue
   nn=int(p[12:14]);stride,base,count,pos=up('<HIII',d,r+26)
   for l in range(count):
    ix=(nn,base+l)
    if ix not in families:continue
    start=off+pos+l*stride
    assert up('<I',data,start)[0]==ix[1] and result[start+11] in (8,9)
    if report:print('W%02d'%nn,ix[1],families[ix],result[start+11]+1,'to 10')
    result[start+11]=9;touched.add(ix)
 assert set(families)==touched
 return bytes(result)
if __name__=='__main__':adjust(v('mhgu_de/tundra.bin'),True)
