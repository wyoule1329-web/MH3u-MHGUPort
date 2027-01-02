from mesh import *
import mrl, emc,sbc
def emc3(i):
 d=resource(mh(i),EMC)
 def pair(o):return struct.unpack_from('>II',d,o)
 def script(off):
  n,o=pair(off);return d[o:o+n]
 def group(pos):
  n,o=pair(pos);return [script(o+i*16) for i in range(n)]
 return [group(i*16+16) for i in range(pair(4)[1])]
def emcg():return emc.parse(resource(gu(),EMC))[1]
if __name__=='__main__':
 for i in (1,0):
  g=mod.parse(resource(tower(i),MOD))
  print('gu',g['meshes'],g['groups'],g['aabb'],g['metadata'],g['mesh_list'][0])
  s=resource(stage(i),MRL)
  print('wii',struct.unpack_from('>4s6I',s),s[28:60])
  print(collections.Counter(b[13] for n,t,b in stage(i) if t==0x241f5deb))
  print('gu',[(n.split('/')[-1],len(d)) for n,t,d in tower(i) if t in [MOD,MRL]])
 for src in [port.arc(get('loc/arc/stage/map_com/m34.arc')),port.arc(get('arc/stage/m34d/m34d.arc')),arc3(pull('arc/stage/m25/m25.arc'))]:
  print([(nm(n),len(b)) for n,t,b in src if 'sbc' in n or len(b)>5000 and t!=0x241f5deb][:12])
 for groups in emc3(59),emc3(61),emcg():
  print(list(map(len,groups)),[s[:6].hex() for s in groups[1][:6]])
