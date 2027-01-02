"""Baleful portrait. The supplied 168 x 168 pixel art uses a four-pixel grid.
Rows contain the colored runs [start, stop) on that original 42-unit grid.
The white surround in chat is transparent in the game's atlas.
"""
import numpy as np
from ref import tools_tex as tex
C=0x00a5c6
L=0xafd05e
D=0xad7573
P=0xffa5c6
G=0x21ff76
K=0x495d2b
def art():
 a=np.zeros((42,42,4),'u1')
 def fill(c,y,x,w,rows=1):
  a[y:y+rows,x:w]=[c>>16,c>>8&255,c&255,255]
 # crest, upper fin and four ribs
 fill(C,1,1,3,3);fill(C,1,5,7);fill(C,2,4,7);fill(C,3,4,6)
 for y,x in [(2,14),(3,12),(4,9)]:fill(C,y,x,16)
 fill(C,5,3,16)
 fill(L,5,1,3,8);fill(L,12,2,4,3);fill(L,14,3,5,3);fill(L,17,4,5);fill(L,17,5,6,2)
 fill(C,7,3,16,3);fill(C,11,3,16,2);fill(C,13,4,16)
 fill(C,15,5,16);fill(C,16,5,10);fill(C,17,6,9)
 fill(C,16,12,16);fill(C,17,14,16)
 fill(C,19,7,10);fill(C,20,7,9);fill(C,20,13,15);fill(C,21,12,15);fill(C,22,12,14)
 # upper coil
 fill(L,2,20,39)
 fill(L,3,18,39);fill(L,4,18,39,2);fill(L,6,17,39)
 fill(L,7,17,34);fill(L,8,17,33);fill(L,9,17,25,3)
 fill(D,4,23,39,2);fill(D,5,22,25,2);fill(D,6,22,24)
 fill(L,10,36,38);fill(L,11,35,39);fill(L,12,34,38,2)
 fill(L,14,34,36);fill(L,15,38,40);fill(L,16,37,41,2);fill(L,18,36,38);fill(L,19,36,37)
 fill(L,9,28,31,5);fill(L,14,28,34);fill(L,15,28,36);fill(L,16,28,35)
 fill(L,12,17,25,2);fill(L,14,18,25,2);fill(L,16,18,25);fill(L,17,19,24)
 fill(L,18,19,23,3);fill(L,20,18,22,2);fill(L,22,17,21);fill(L,23,16,20);fill(L,24,15,18)
 fill(L,24,8,17);fill(L,25,6,16)
 fill(D,7,21,23,10)
 fill(D,17,21,23);fill(D,18,21,23,2);fill(D,20,20,22);fill(D,21,19,21);fill(D,22,18,20);fill(D,23,17,19)
 fill(G,13,19,20);fill(G,14,20,22);fill(G,15,21,23);fill(G,16,22,25)
 fill(G,17,23,26);fill(G,18,24,28);fill(G,19,25,29);fill(G,20,26,28);fill(G,21,26,29)
 fill(G,22,26,31);fill(G,23,25,32);fill(G,24,22,27);fill(G,24,32,35);fill(G,25,21,25);fill(G,26,21,24);fill(G,27,20,23);fill(G,28,21,22)
 fill(P,14,19,20);fill(P,15,20,21);fill(P,16,21,22);fill(P,17,22,23);fill(P,18,23,24)
 fill(P,19,23,25);fill(P,20,23,26);fill(P,21,24,26);fill(P,22,23,26);fill(P,23,22,25)
 fill(L,18,34,36);fill(L,19,35,38);fill(L,20,36,38);fill(L,21,37,39)
 # lower coil
 fill(L,26,4,8,2);fill(L,27,3,6,2);fill(L,29,2,6,9);fill(L,30,1,3,6)
 fill(L,37,3,7,2);fill(L,39,5,34);fill(L,40,6,31)
 fill(D,23,12,17);fill(D,24,9,16);fill(D,25,7,9);fill(D,26,6,8)
 fill(D,27,5,7,11);fill(D,38,6,8);fill(D,39,7,9)
 fill(C,27,9,16);fill(C,28,7,16,2);fill(C,31,7,17,2)
 fill(C,34,7,21,2);fill(C,37,7,24);fill(C,38,8,23)
 fill(L,26,30,37);fill(L,27,27,38);fill(L,28,26,39);fill(L,29,25,40)
 fill(L,30,24,40);fill(L,31,22,40);fill(L,32,21,40);fill(L,33,20,40)
 fill(L,34,21,40,2);fill(L,36,20,39);fill(L,37,24,38);fill(L,38,23,36)

 fill(K,27,33,37);fill(K,28,32,37);fill(K,29,32,38);fill(K,30,33,37)
 return a
def resize(a,n):
 p=((np.arange(n)+.5)*42//n).astype(int)
 return a[p[:,None],p]
def sheet(raw,n):
 w,h,b,bh,off,size=tex.gu_layout(512*(n//72),512*(n//72),1,'bc3')[0]
 blocks=tex.deswizzle(raw[24:],w,h,b,bh)
 tile=resize(art(),n)
 # Exclude transparent black from endpoint selection on the edge.
 z=tex.to_blocks(tile).reshape(-1,16,4).copy()
 ok=z[:,:,3]!=0
 mi=np.arange(len(z))
 z[:,:,:3]=np.where(ok[:,:,None],z[:,:,:3],z[mi,ok.argmax(1),:3][:,None])
 tile=tex.from_blocks(z.reshape(-1,4,4,4),n//4,n//4)
 blocks[5*n//4:6*n//4,n//4:2*n//4]=tex.bc_encode(tile,'bc3').reshape(n//4,n//4,16)
 return raw[:24]+tex.swizzle(blocks,16,bh)
