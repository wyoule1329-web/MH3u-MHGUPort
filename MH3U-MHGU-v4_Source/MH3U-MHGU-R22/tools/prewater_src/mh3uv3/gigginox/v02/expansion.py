"""Jhen G4 v3. Expand only the verified offsets of the supplied PreWater build."""
from mod import *
IPS='FB08F1D20FD1204FE7070672777F869B.ips'
def original():
 return az.read(next(k for k in az.namelist() if k.endswith('/exefs/'+IPS)))
def entries(d):
 assert d[:5]==b'IPS32' and d[-4:]==b'EEOF'
 p=5
 while d[p:p+4]!=b'EEOF':
  addr,n=up('>IH',d,p);p+=6
  yield addr-256,p,d[p:p+n]
  p+=n or 3
 assert p+4==len(d)
# GU 1.4 shop and result object. The capacity, final ID, and upper
# bound for ID-1 differ. Do not edit sentinels or the save bit width.
limit_sites=[0x6F3DF8,0x6F90F4,0x6FA504,0x6FA7EC,0x6FBA28,0x6FCEBC,0x6FCF98,0x6FCFB0,0x6FD020,0x6FD0E0,0x6FD19C,
 0x7054E8,0x709438,0x7094EC,0x7094F4,0x72F2B0,0x72F890,0x72FA24,0x72FBF4,0x744394,0x78D9E4,
 0x383F14,0x383F38,0x383F78,0x383F88,0x383F9C,0x383FD8]
limit={i:3290 for i in limit_sites}
limit.update({i:3291 for i in (0x6fd0e0,0x383f14,0x383f78)})
limit.update({i:3292 for i in (0x744394,0x383f38,0x383f88,0x383f9c,0x383fd8)})
notes_sites={0x55ff3c,0x5246bc,0x524750,0x55ff84,0x5b0cb8}
