"""Evaluate the actual rig and collision data over both passes of each sweep."""
from sweepfix import REGULAR,BALEFUL,FRONT,REAR
from skeleton import tm,world,vertices,np
from arcpack import read
from pathlib import Path
from struct import unpack_from as u


def gap(hts,group,model,f,pts):
    count,start=u('<2I',hts,16+8*group)
    out=[]
    for j in range(start,start+48*count,48):
        a,b,kind,r=u('<3H6xf',hts,j)
        assert kind in (0,2)
        def center(joint,p):
            return f[:,model['remap'][joint],:3]@np.array([*u('<3f',hts,p),1.])
        s=center(a,j+16)
        t=center(b,j+32) if kind==2 else s
        dx=pts-s[:,None]
        vec=(t-s)[:,None]
        wt=(dx*vec).sum(2)/np.maximum(1.e-6,(vec*vec).sum(2))
        out.append(np.linalg.norm(dx-vec*np.clip(wt,0,1)[:,:,None],axis=2)-r)
    return np.minimum.reduce(out)


def check(file):
    old,rows=[read((Path(root)/file).read_bytes())[1] for root in ('V3','Patch')]
    assert all(old[i]==rows[i] for i in (6,10,654))
    model=tm.parse(rows[6][2])
    src=vertices(model)
    lead=np.frombuffer(model['vb'],'u1').reshape(-1,28)[:,16]
    scale,=u('<f',rows[654][2],21)
    assert abs(scale-.70)<1.e-6
    print(file)
    for side,plan in enumerate((FRONT,REAR)):
        row=model['mesh_list'][15 if side else 22]
        offset=row['vertexStart']+row['streamOff']//28
        idx=np.arange(offset,offset+row['numVertices'])
        # Skin of the terminal joints. Exclude the sac and larvae.
        j=model['remap'][143 if side else 3]
        idx=idx[(lead[idx]>=j)&(lead[idx]<=j+2)]
        assert len(idx)==(342 if side else 636)
        total=0
        counts=np.zeros(2)
        minimum=np.inf
        step=0
        frames=0
        for slot,(a,b,c,d) in plan.items():
            for pass_id,(start,end) in enumerate(((a,b),(c,d))):
                n=end-start
                f=world(model,rows[10][2],slot,np.arange(start,end))
                pts=(f[:,:,:3,:].transpose(0,2,1,3).reshape(-1,4*model['bones'])@src[:,idx]).reshape(n,3,-1).transpose(0,2,1)
                tip=f[:,j,:3,3][:,None,:]
                other=f[:,model['remap'][3 if side else 143],:3,3][:,None,:]
                speed=np.linalg.norm(np.diff(tip[:,0],axis=0),axis=1)
                step=max(step,speed.max()*scale)
                margins=[]
                for version,data in enumerate((old,rows)):
                    group=(14 if version or pass_id else 4) if side else 29
                    h=data[651][2]
                    counts[version]+=(gap(h,group,model,f,pts)<=0).sum()
                    margins.append(-gap(h,group,model,f,tip)[:,0])
                    if version:
                        minimum=min(minimum,gap(h,group,model,f,other).min()*scale)
                assert np.all(margins[1]>=204.99)
                assert np.all(margins[1][:-1]+margins[1][1:]>speed)
                frames+=n
                total+=n*len(idx)
        rates=counts/total*100
        assert rates[1]>rates[0] and rates[1]>85 and minimum>400
        print('PASS %s, %d active poses. Tip mesh sample coverage %.1f%% to %.1f%%.'%
              ('tail' if side else 'mouth',frames,*rates))
        print('     Largest one-frame step %.1f, tip diameter %.1f, opposite joint clearance at least %.1f.'%
              (step,410*scale,minimum))


if __name__=='__main__':
    for k in (REGULAR,BALEFUL):
        check(k)
