from volcanic import *
v4=zipfile.ZipFile('CoastalVolcanoV4.zip')
r={n:d for n,t,d in arc(v4.read(ROOT+NX+'loc/arc/stage/map_com/m42.arc'))}
for a in range(1,10):
 try:
  rec,stops=plan(a)
  b=network(a,r[f'stage/_way_point/map05/m05a{a:02}'],stops)
 except Exception as e:print('issue',a,repr(e))
for n,t,b in arc(Path('scratch/sp5/routes44.arc').read_bytes()):
 print(n,hex(t))
