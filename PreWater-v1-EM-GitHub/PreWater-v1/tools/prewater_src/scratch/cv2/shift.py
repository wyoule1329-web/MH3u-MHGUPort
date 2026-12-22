from verify import *
elf=ELF.read_bytes();arr={(u,v):np.array(p) for u,v,_,_,_,p,_ in paths(elf)}
p=arr[9,10];print('start',p)
near=np.array([-694,137,-598])
print('from gather',np.linalg.norm((near-p)[::2]))
for gap in [320,370,415,470,530,590,645]:
 options=[]
 for deg in range(-50,-16):
    x=np.deg2rad(deg);axis=np.array([np.sin(x),0,-np.cos(x)])
    r=185
    q=p+[0,-160,0]+axis*(r+gap)
    dist=np.linalg.norm((q-near)[::2])-r
    if dist<50:continue
    c=approach_checks({(10,9,0):(q,r,1800)},arr)[0]
    options.append((min(c[3:]),int(dist),deg,(q-p).round().astype(int).tolist(),c))
 print(gap,sorted(options,reverse=True)[:1],flush=True)
