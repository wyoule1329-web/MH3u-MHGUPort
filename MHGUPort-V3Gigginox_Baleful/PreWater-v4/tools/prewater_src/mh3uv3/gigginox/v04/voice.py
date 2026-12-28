"""Cafe DSPW mono Nintendo DSP-ADPCM -> NX native wave resource.
The sample payload already uses the same 14-sample frames on both systems."""
from scan import *
import csv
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

def cuepoints(d,order='<'):
 tab=1040 if order=='<' else 4112
 for j in range((up(order+'I',d,tab+4)[0]-tab)//8):
  id,o=up(order+'II',d,tab+8*j)
  assert id==up(order+'I',d,o)[0]
  n=up(order+'H',d,o+4)[0]
  for i in range(n):
   h=o+up(order+'I',d,o+12+8*i)[0]
   f,num=up(order+'HH',d,h)
   for r in range(num):
    pos=h+up(order+'I',d,h+4+4*r)[0]
    c,k=up('<HH',d,pos)
    if c==0x163 and k==3:yield id,f,*up(order+'3H',d,pos+16),pos+16

