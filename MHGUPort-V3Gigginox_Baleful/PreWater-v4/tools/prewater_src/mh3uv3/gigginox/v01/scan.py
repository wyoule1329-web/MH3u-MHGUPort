from mod import *
import wii as w, collections as C
from ref import tools_mod as tm
M=0x58a15856;T=0x241f5deb
pe=w.cafe(w.em(4));ku=read(P('base/khezu.arc').read_bytes())[1]
def lm(entries):
 return [(k,d) for k,t,d in entries if d[:4] in [b'\0TML',b'LMT\0']]
def clips(d,e):
 return up(e+str(up(e+'H',d,6)[0])+'I',d,8)
