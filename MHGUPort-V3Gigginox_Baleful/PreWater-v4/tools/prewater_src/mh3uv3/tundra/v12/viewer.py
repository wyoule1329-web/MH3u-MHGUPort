"""Create a standalone viewer of measured transition positions in both archives."""
import json
from verify12 import *
def diagram(folder):
    files=[get_map(folder/name)for name in (RESTORE,PATCH)]
    data=[]
    for j,raw in enumerate(files):
        _,exits,landing=planes(raw)
        terrain=collision(list(entries(raw)))
        pack=[]
        for a in range(10):
            segs=[]
            if j==1 or a==5:
                h=80+float(np.median([x[1]for k,x in landing.items()if k[1]==a]))
                w=terrain[a,'w']
                b=w[:,[1,2,0]]
                mask=(w[:,:,1]>h)!=(b[:,:,1]>h)
                v=w[mask];d=b[mask]-v
                segs=np.rint((v+d*((h-v[:,1])/d[:,1])[:,None])[:,::2]).astype(int).reshape(-1,4).tolist()
            ed={b:tuple(round(x,3) for x in (*e,*landing[b,a][:3],landing[b,a][3]*360/65536)) for (u,b),e in exits.items()if u==a}
            pack.append([segs,ed])
        data.append(pack)
    view=Path(__file__).with_name('viewer.html').read_text(encoding='utf8')
    (folder/'Tundra-Positions.html').write_text(view.replace('/*ROUTE_DATA*/',json.dumps(data,separators=(',',':'))),encoding='utf8')
if __name__=='__main__':diagram(Path(sys.argv[1]))
