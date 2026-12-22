from uro import *
import sys
def units(d):
    n,m=struct.unpack_from('<HH',d,16)
    r=np.frombuffer(d,'<u4',4*n,48).reshape(-1,4)
    addrs=sorted(set([48+int(o>>8) for o in r.ravel() if o>>8]+[48+int(t) for t in np.frombuffer(d,'<u4',m,48+16*n) if t]+[len(d)]))
    def block(w):
        i=int(w>>8)+48
        if i==48:return b''
        return d[i:addrs[addrs.index(i)+1]]
    for i,ws in enumerate(r):
        h,u,k,p=[block(w) for w in ws]
        yield i,(h,u,k,p),tuple(int(w&255) for w in ws)
if __name__=='__main__':
 for n,t,b in rows:
    if t!=0x6d5ae854 or not any(n.endswith(k) for k in sys.argv[1:]): continue
    print(n,len(b))
    for i,(h,u,k,p),ts in units(b):
        paths=[z.decode() for z in re.findall(rb'effect\\base\\([A-Za-z0-9_]+)',h+u+k+p)]
        print('%2d'%i,*['%08x'%x for x in struct.unpack_from('<II',h)], u[72:76].hex(), 't',ts[1], ','.join(paths)[:44], 'l',len(h),len(u))
