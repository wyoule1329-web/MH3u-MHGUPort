from pathlib import Path
from zipfile import ZipFile
import os,sys,hashlib
from struct import unpack_from as u,pack_into as put,pack
from arcpack import read,build
from catalog import tables,sections
from ref import tools_mod as tm,tools_tex as tex
root='romfs/nativeNX/'
V=ZipFile(os.environ.get("PREWATER","v4.zip"))
B=ZipFile(os.environ.get("BALEFUL","Baleful-Gigginox-G2-v1-for-v20.zip"))
R=ZipFile(os.environ.get("GU_ROM","rom.zip"))
def src(z,k):return z.read(next(x for x in z.namelist() if x.endswith('/'+k) or x==k))
def file(k):return src(B,k) if root+k in B.namelist()else src(V,k)
def arc(k):return read(file(k))[1]
def wp(i):return f'arc/weapon/w11/{i:03}.arc'
def armor(g,n,p):return f'arc/player/com/{g}/{n:03}/{p}.arc'
def rows(d,names):
 for name,start,n,row,data in tables(d):
  if name.split('\\')[-1].replace('GMD/','') not in names:continue
  for j in range(n):yield name,start+j,data[j] if isinstance(data,list)else data[j*len(data)//n:(j+1)*len(data)//n]
def reg(n):return file(f'mhgu_de/{n}.bin')
import wii,gx,zlib
def rodata():
 raw=wii.A.read(next(k for k in wii.A.files if k.endswith('.rpx')))
 for j in range(u('>H',raw,48)[0]):
  _,typ,flags,addr,p,n,*_=u('>10I',raw,u('>I',raw,32)[0]+40*j)
  if typ==1 and addr==0x1010a000:
   return zlib.decompress(raw[p+4:p+n]) if flags&0x8000000 else raw[p:p+n]
def txt(d):return d[-u('>I',d,32)[0]:].decode(errors='replace').split(chr(0))
def strings():return {k.split(chr(92))[-1][:-4]:txt(d) for k,t,d in wii.cafe('arc/ID/ID_res_eng.arc') if d[:4]==b'\0DMG'}
art=[('Helm',313,0x21f98),('Body',317,0x19400),('Arm',310,0x1b728),('Waist',314,0x1d990),('Leg',316,0x1fc88)]
M,T,L=0x58a15856,0x241f5deb,0x2749c8a8
parts=['helm','body','arm','wst','leg']
def raw(g,n,p):return wii.cafe(f'arc/player/mod/{g}/pl{n}/{g}_{p}{n}.arc')
def one(rows,t):return next(d for k,typ,d in rows if typ==t)
def names(m):return [m[i:i+128].split(b'\0')[0].decode() for i in range(u('>I',m,48)[0],u('>I',m,48)[0]+128*u('>H',m,10)[0],128)]
def mh3mats(r):
 d=one(r,L);count,nt,_,tp,mp=u('>5I',d,8)
 paths=[d[tp+76*i+12:tp+76*i+76].split(b'\0')[0].decode() for i in range(nt)]
 wmap={w[1]:w for j in range(count) for w in [u('>15I',d,mp+60*j)]}
 for k in names(one(r,M)):
  w=wmap[zlib.crc32(k.encode())^0xffffffff]
  refs={tag:v for _,v,tag in (u('>3I',d,w[13]+i*12) for i in range(8))}
  yield k,w,paths[refs[0xcd06f189]-1],paths[refs[0xe88e618a]-1] if refs[0xe88e618a] else None
def pmrl(r):
 d=one(r,L)
 for j in range(u('<I',d,8)[0]):
  w=u('<15I',d,u('<I',d,24)[0]+60*j)
  block=d[w[13]:w[13]+w[2]]
  params=[u('<3I',block,j*12)for j in range(w[6]&4095)]
  yield w,block,params
def nxtex(d,mips=True):
 w,h,f=gx.info(d);fmt={11:'bc1',12:'bc3'}[f]
 z=gx.gu(d,fmt)
 if not mips:return z
 n=max(w,h).bit_length()
 # Rebuild the mip tail in NX layout. Base blocks remain identical.
 img=tex.decode(z);chain=tex.mip_chain(img,2)
 val=tex.encode_gu(chain[1],fmt,n-1)
 lay=tex.gu_layout(w,h,n,fmt)
 assert len(z)-24==lay[0][-1] and len(val)-20-4*(n-1)==sum(k[-1] for k in lay[1:])
 size=sum(k[-1] for k in lay)
 return tex.gu_header(w,h,n,tex.GU_FMT[fmt],[l[4] for l in lay],size)+z[24:]+val[20+4*(n-1):]
import numpy as np
import regear
from ref import model
def crc(k):return zlib.crc32(k.encode())^0xffffffff
def sha(d):return hashlib.sha256(d).hexdigest()
def stem(g,n,p):return f'player\\mod\\{g}\\pl{n}\\{g}_{p}{n}'
OUT=Path('dist')
PATCH='Lucent-and-Glacial-v6-to-v7.zip'
TUNDRA='mhgu_de/tundra.bin'
ORIGINALS={
 TUNDRA:'adf4544105f81bc8bc6dc7b84007dbb9d5a1dffa5ee6ce05dd8c145dc20466d5',
 wp(32):'776c358899becf6807435882701a104c97ac2442552bb7f5207d0b5d0d887e1e',
}
def families():
 for j in range(2):
  for g in 'mf':
   for p in parts:
    yield g,143+j,569+j,p
