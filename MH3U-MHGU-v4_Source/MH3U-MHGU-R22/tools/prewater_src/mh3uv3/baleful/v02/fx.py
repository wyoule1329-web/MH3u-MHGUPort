from struct import unpack_from as up
def efl_units(d):
 sig,version,size,fps,n,tail=up('<4sIIfHH',d)
 assert sig==b'EFL\0' and version==0x20120306 and size+48==len(d)
 hdr=48+n*16
 blocks={}
 for i in range(n):
  for field,w in enumerate(up('<4I',d,48+i*16)):
   if w>>8:
    p=48+(w>>8)
    info=(field,w&255 if field==1 else 0)
    assert blocks.setdefault(p,info)==info
 for off in up('<%dI'%tail,d,hdr):
  if off:
   assert blocks.setdefault(48+off,(4,0))==(4,0)
 starts=sorted(blocks)
 assert starts[0]>=hdr+4*tail and starts[-1]<len(d)
 for start,end in zip(starts,starts[1:]+[len(d)]):
  field,kind=blocks[start]
  if field==1:
   assert kind in (0,1,2,5) and end-start>=80
   yield kind,start,end

def rgb_fields(b):
 # All offsets refer to the unit, not the start of the EFL.
 yield 0x48
 yield 0x4c
 a=up('<H',b,0x42)[0]
 while a and a+4<=len(b):
  n,shape,_,prop=b[a:a+4]
  if not n or shape!=2:break
  assert a>=80 and a+4+n*12<=len(b)
  if prop==0:
   for i in range(n):
    yield a+8+12*i
    yield a+12+12*i
  a+=4+12*n

