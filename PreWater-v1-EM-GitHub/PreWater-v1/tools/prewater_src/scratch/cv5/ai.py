from find import *
keys=[1,2,7,9,19,44,62,63,64,65,71,72,74]
@lru_cache(None)
def data(m):
 return {t:d for n,t,d in cafe_arc(CAFE/f'arc/enemy/em{m:03}.arc') if t in (0x3aabba02,0x3bfedd61,0x2e897056)}
def script(m):
 b=data(m)[0x3aabba02]
 for c in range(int.from_bytes(b[8:12],'big')):
  l,x=struct.unpack_from('>II',b,16+16*c)
  for j in range(min(l,100)):
   k,o=struct.unpack_from('>II',b,x+16*j)
   sc=b[o:o+k]
   if b'\x2a\x01\x05' in sc:
    yield c,j,sc.split(b'\x2a\x01\x05')[-1].split(b'\x2a\x01')[0]
if __name__=='__main__':
 for m in keys:
  print(m,data(m)[0x3aabba02][:32].hex(),[(c,j,len(sc),sc[:12].hex()) for c,j,sc in script(m)][:13])
