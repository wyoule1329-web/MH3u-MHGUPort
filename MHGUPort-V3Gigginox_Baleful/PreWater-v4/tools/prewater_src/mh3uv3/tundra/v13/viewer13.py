"""Build the offline comparison with a measured connected-floor overlay."""
import json
from build13 import *
from traverse import Area

def viewer(previous,outdir):
    folder=Path(outdir)
    data=[]
    for j,raw in enumerate([get_map(previous),get_map(folder/PATCH)]):
        _,exits,landing=planes(raw)
        terrain=collision(entries(raw))
        areas=[]
        for a in range(10):
            segs=[];runs=[]
            if j==1:
                h=80+float(np.median([x[1] for k,x in landing.items() if k[1]==a]))
                w=terrain[a,'w']
                b=w[:,[1,2,0]]
                mask=(w[:,:,1]>h)!=(b[:,:,1]>h)
                v=w[mask];d=b[mask]-v
                segs=np.rint((v+d*((h-v[:,1])/d[:,1])[:,None])[:,::2]).astype(int).reshape(-1,4).tolist()
                grid=Area(terrain,a,landing,20,80)
                labels=grid.region(grid.safe)
                region=grid.nearest(labels,next(p for (j0,i),p in landing.items() if i==a))
                assert region>=0
                for M,z in zip(labels==region,grid.z[:,0]):
                    changes=np.flatnonzero(np.diff(np.r_[False,M,False])).reshape(-1,2)
                    for lo,hi in changes:
                        x0=int(grid.x[0,0])-10
                        runs.append([int(x0+lo*20),int(z),int(x0+hi*20),int(z)])
            ed={b:tuple(round(x,3) for x in (*e,*landing[b,a][:3],landing[b,a][3]*360/65536)) for (u,b),e in exits.items()if u==a}
            areas.append([segs,ed,runs])
        data.append(areas)
    view=Path(__file__).with_name('viewer13.html').read_text(encoding='utf8')
    (folder/'Tundra-Reachability.html').write_text(view.replace('/*ROUTE_DATA*/',json.dumps(data,separators=(',',':'))),encoding='utf8')
if __name__=='__main__':viewer(*sys.argv[1:])
