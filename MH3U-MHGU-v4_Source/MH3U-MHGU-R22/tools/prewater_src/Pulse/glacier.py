from common import *
s57=list(cafe_arc(args.glacial))
b57=[b for n,t,b in s57 if b.startswith(b'\0TML')and 'mot_em' in n]
def anims(b,end):
 return list(struct.unpack_from(end+str(struct.unpack_from(end+'H',b,6)[0])+'I',b,8))
def tracks(b,i,end='>'):
 o=anims(b,end)[i];start,n=struct.unpack_from(end+'2I',b,o)
 for k in range(n):
  a=start+36*k
  ty=b[a:a+4]
  length,off=struct.unpack_from(end+'2I',b,a+8)
  br=struct.unpack_from(end+'I',b,a+32)[0]
  yield (ty if end=='<' else ty[::-1],b[a+4:a+8],b[a+16:a+32],b[off:off+length],b[br:br+32] if br else b'')

BEAMS=((87,4),(204,27),(209,28),(218,11))
def swap(b,width):
 return np.frombuffer(b,'u'+str(width)).byteswap().tobytes()
def convert(track,frames):
 ty,w,ref,buf,bound=track
 codec=ty[0]
 if buf:
  buf=swap(buf,{4:2,6:8,11:4,12:4}[codec])
  if codec==4:dur=np.frombuffer(buf,'<u2')[3::4]
  elif codec==6:dur=np.frombuffer(buf,'<u8')>>56
  else:dur=np.frombuffer(buf,'<u4')>>28
  assert int(dur.sum())==frames-1,(ty.hex(),dur.sum(),frames)
 else:assert codec==2
 return ty,swap(w,4),swap(ref,4),buf,swap(bound,4)
def transplant(dst):
 temp=bytearray(dst)
 def add(buf):
  if not buf:return 0
  temp.extend(bytes(-len(temp)%16));at=len(temp);temp.extend(buf);return at
 expected={}
 for i,j in BEAMS:
  bank=b57[i//100];so=anims(bank,'>')[i%100]
  o=lmt.anims(dst)[j];tr,n,frames,loop=struct.unpack_from('<4I',dst,o)
  assert (frames,loop)==struct.unpack_from('>II',bank,so+8)
  donor={x[0][1:]:x for x in tracks(bank,i%100)}
  assert len(donor)==n==37
  expected[j]=[]
  for k,old in enumerate(tracks(dst,j,'<')):
   p=tr+36*k;key=dst[p+1:p+4]
   part=donor.pop(key)
   # Retain GU's world displacement and event timing.
   if key[-1]==255:
    expected[j].append(old)
    continue
   data=convert(part,frames)
   expected[j].append(data)
   ty,w,ref,buf,bound=data
   temp[p:p+36]=ty+w+struct.pack('<II',len(buf),add(buf))+ref+struct.pack('<I',add(bound))
  assert not donor
  print('MH3U motion',i,'-> GU bank 2 slot',j,frames,'frames, changed tracks',sum(x!=y for x,y in zip(tracks(dst,j,'<'),expected[j])))
 out=lmt.with_tracks(dst,bytes(temp),[(j,j)for i,j in BEAMS])
 for j,want in expected.items():assert list(tracks(out,j,'<'))==want
 return out
def glacial():
 rows=list(arc(current(ICE)))
 source=one(s57,'em057_041')
 assert source[:4]==b'\0LFE'
 a=48+int.from_bytes(source[69:72],'big')
 frost=source[a+72:a+76][::-1][:3]
 assert frost==bytes([210,235,255])
 out=[];found=set()
 for n,t,b in rows:
  if n=='enemy/em049/em049_00/mot/em049_00_2':
   b=transplant(b)
  if n=='effect/em/em049/em049_01_002_s':
   b=bytearray(b)
   for j in range(3):
    off=52+j*16;assert b[off]==5
    base=48+(u(b,off)>>8)
    for index in [base+72,base+76]:
     rgb=b[index:index+3]
     b[index:index+3]=bytes(round(.32*c+.68*src*max(rgb)/255) for c,src in zip(rgb,frost))
   b=bytes(b)
  if b[:4]==b'EFL\0':found.add(n.split('/')[-1].encode())
  if n=='effect/pel/em/em049_01b':
   for name in sorted(found):
    if name.startswith(b'em049_01_'):
     b=b.replace(name.replace(b'_01_',b'_00_'),name)
   assert b'em049_00_013' not in b and b'em049_01_013' in b
   assert b'em049_00_' not in b.replace(b'em049_00_500',b'')
  out.append((n,t,b))
 assert sum(x!=y for x,y in zip(out,rows))==3
 raw=pack(out)
 assert list(arc(raw))==out
 return raw
if __name__=='__main__':print(len(glacial()))
