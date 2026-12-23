from find7 import *
gu=Path('scratch/gu/nativeNX')
def load(path):return list(arc((gu/path).read_bytes()))
def folder(s):return load(f'arc/stage/m{s:02}d/m{s:02}d.arc')
def sht(rows):
 for n,t,b in rows:
  if t==gs.T_SDL and '-k' in n:
   obj=gs.parse(b)
   vals={e['name']:gs.values(obj,e) for e in obj['ents'] if e['times'] is not None}
   print(n.split('/')[-1],len(b),' '.join(str(vals.get(key,[''])[0])for key in ['mId','mType','mLevel','mAtType','mAtRadius','mCheckCylinderHeight','mKowareSeReqArea','mpModel']))
if __name__=='__main__':
 for s in (5,8):
  print(s)
  rows=load(f'loc/arc/stage/map_com/m{s:02}.arc')
  for n,t,b in rows:
   if t==0x2dd067f:print(n,len(b),list(struct.iter_unpack('<4BH',b[8:]))[:22])
   if t==sbc.T_SBC and n.endswith(('w00','g00')):
    obj=sbc.parse(b)
    if len(obj['parts'])>1:print(n.split('/')[-1],[v['id']for v in obj['parts']])
  sht(folder(s))
 print('sdl V6');sht(arc(read(shared)))
 print('K04 source')
 for n,t,b in stage(4):
  if t!=gs.T_SDL or not '-k' in n:continue
  print(n)
  print([(name,typ,count)for i,typ,parent,name,count,pos,st in sdl.tracks(b) if count and pos][:32])
 for r in scene.cafe_meshes(4):
  if '_SP' in r[1]:
   print(r[1],r[2].split('/')[-1],len(r[4]),bounds(r[4]))
