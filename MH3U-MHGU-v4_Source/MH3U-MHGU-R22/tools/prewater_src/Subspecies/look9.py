from n9 import *
import sys
sys.path.append('Sandy-Plains-v8/src')
import huntroutes as hr
exec(open('Sandy-Plains-v8/src/fields.py').read(),hr.__dict__)
if __name__=='__main__':
 for h,m in [(55,73),(42,53)]:
  try: print(m,hr.links(m))
  except Exception as e:print(type(e),e)
  print('areas',[(k,len(p))for k,p in hr.points(m)[0].items()])
  for i,g in enumerate(hunt.cafe(one(m,'em_cmd00'))):
   for j,w in enumerate(g):
    if b'\x2a\x01\x02'in w:print('route',i,j,w.split(b'\x2a\x01\x02')[-1][:90].hex())
  print('gu',[(i,j,len(w))for i,g in enumerate(emc.parse(one('em%03d_00'%h,'cmdtbl'))[1])for j,w in enumerate(g) if b'\x92\x00' in w])
  for n,t,b in stock(h):
   if n.startswith('enemy/area'):print(n,list(xfs.parse(b)),str(xfs.parse(b))[:130])
 a=base(NX+'mhgu_de/great_baggi.bin')
 for k,b in f.sections(a):
  if k==b'FILE':
   print('file',f.u(b),f.u(b,4),len(b),[f.u(b,8+i*4)for i in range(51)])
 print('stored',[p for p in known() if 'arc/enemy/em085_' in p])
 print('Wrog',[(n,hex(t))for n,t,b in arc(base(NX+'arc/enemy/em085_13.arc')) if n.startswith('enemy/')][:22])
