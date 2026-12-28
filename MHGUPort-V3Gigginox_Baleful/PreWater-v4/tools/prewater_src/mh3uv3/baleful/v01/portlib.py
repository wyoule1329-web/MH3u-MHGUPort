from paths4 import *
from struct import pack_into, pack as pk
def put(o,buf):
 o.extend(bytes(-len(o)%16));addr=len(o);o.extend(buf);return addr
def rawtrack(d,h):
 size,ptr=up('<II',d,h+8);b=up('<I',d,h+32)[0]
 return bytearray(d[h:h+36]),d[b:b+32] if b else b'',d[ptr:ptr+size]
def packbank(o,h,d,rows):
 # Layout matches the native descriptor array, bounds, key data and four events.
 p=len(o);pack_into('<II',o,h,p,len(rows));o.extend(bytes(36*len(rows)))
 for head,bd,payload in rows:
  pack_into('<I',head,32,put(o,bd) if bd else 0)
 for j,(head,bd,payload) in enumerate(rows):
  pack_into('<II',head,8,len(payload),put(o,payload) if payload else 0)
  o[p+36*j:p+36*j+36]=head
 o.extend(bytes(-len(o)%4))
 ev=up('<I',d,h+52)[0];block=bytearray(d[ev:ev+320])
 assert len(block)==320,(len(block),h,ev)
 for j in range(4):
  offset=288+j*8
  assert up('<II',block,64+j*72)==(1,ev+offset)
  pack_into('<I',block,68+j*72,len(o)+offset)
 pack_into('<I',o,h+52,len(o));o.extend(block)
def convert(src,base):
 assert src[:4]==b'DSPW' and up('>I',src,24)[0]==1
 assert base[:8]==b'\2\0\0\0\1\0\0\1' and not any(base[56:96])
 count,nibbles,rate=up('>3I',src,32);raw=(nibbles+1)//2
 assert rate==48000 and raw==(count+1)//2+(count+13)//14
 assert not any(src[96:100])
 header=bytearray(base[:120]);header[8:16]=pk('<If',raw,count/rate)
 header[24:56]=pk('<16h',*up('>16h',src,60))
 header[96:120]=pk('<6I',count,rate,0,0,count-1,0)
 size=(raw+255)&~255
 assert len(src)>=128+raw
 body=src[128:128+raw];assert max(body[::8])<128
 return bytes(header)+body.ljust(size,b'\0')
