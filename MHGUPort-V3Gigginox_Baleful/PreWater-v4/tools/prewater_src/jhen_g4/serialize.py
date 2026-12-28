"""Table serializers adapted for appended package sections."""
from catalog import *
from arcpack import read,build
P=struct.pack
def align(d):return d+bytes(-len(d)%4)
def pack(base,extra):
 sec=list(sections(base))+extra
 pos=32+12*len(sec)
 directory=base[:6]+P('<H',len(sec))+base[8:32]
 body=b''
 for tag,chunk in sec:
  directory+=P('<4sII',tag.encode(),pos+len(body),len(chunk))
  body+=align(chunk)
 assert list(sections(directory+body))==sec
 return directory+body
def block(rows,text=False):
 buf=bytearray(P('<I',len(rows))+bytes(len(rows)*(16 if text else 40)))
 def append(chunk):
  off=len(buf);buf.extend(align(chunk));return off
 strings={}
 def put(s):
  if s not in strings:strings[s]=append(s.encode()+bytes(1))
  return strings[s]
 for j,(name,base,row,payload) in enumerate(rows):
  loc=put(name)
  if text:
   count=len(payload)//7
   assert count and len(payload)==count*7
   refs=append(P('<%dI'%len(payload),*(put(q) for q in payload)))
   struct.pack_into('<4I',buf,4+16*j,loc,base,count,refs)
  else:
   n,rem=divmod(len(payload),struct.unpack_from('<H',row,26)[0]);assert n and not rem
   buf[4+40*j:44+40*j]=P('<II',loc,0)+row[8:28]+P('<III',base,n,append(payload))
 return bytes(buf)
