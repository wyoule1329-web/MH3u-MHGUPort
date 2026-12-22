from show import *
import xfs
def report(rows):
 for n,t,b in rows:
  if b[:4]==b'XFS\0' and b'mPartsVisible' in b:
   print(n,hex(t),len(b))
   r=xfs.parse(b)
   for j,s in enumerate(r['mPartsVisibleGroupList']['mpArray']):
    a=s['mPartsVisibleInfo']
    print(j,[(str(o)) for o in (a if type(a)==list else [a])][:2]) if a else None
if __name__=='__main__':
 for k in ['em085_02','em047_00']:
  report(mon(k))
