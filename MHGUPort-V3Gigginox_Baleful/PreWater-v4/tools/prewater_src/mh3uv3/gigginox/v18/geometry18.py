"""Independent joint and collision measurements on the actual v17 archive."""
import argparse
from pathlib import Path
import numpy as np
from dimensions17 import tm,world,read,clips
from upgrade18 import BOSS,digest,INPUTS
from sweeps18 import FRONT,BACK
from struct import unpack_from as u

def exercise(path):
    d=(path/BOSS).read_bytes()
    assert digest(d)==INPUTS[BOSS]
    rows=read(d)[1]
    model=tm.parse(rows[6][2])
    motion=rows[10][2];hts=rows[651][2]
    def j(joint):return model['remap'][joint]
    assert (j(3),j(143))==(22,39)
    count=0
    for rear,bank in enumerate([FRONT,BACK]):
        for slot,(a,b,p,q) in bank.items():
            # Inverse of the phase warps used by the shipped conversion.
            n=u('<I',motion,clips(motion,'<')[slot]+8)[0]
            plan={1:([0,22,42,84,192],[0,20,49,89,170]),
                  11:([0,37,85,192],[0,29,70,150]),
                  2:([0,38,86,192],[0,30,70,120]),
                  10:([0,49,192],[0,55,126])}.get(slot,([0,38,86,192],[0,34,66,170]))
            ref=[24,52,80,116] if rear else [34,50,84,108]
            start,stop,second,recovery=np.ceil(np.interp(ref,*plan)).astype(int)
            assert (start,stop,second)==(a,b,p) and 0<=recovery-q<=2
            mats=world(model,motion,slot,np.arange(n))
            at=lambda joint,offset: (mats[:,j(joint),:3,:]@np.array((*offset,1.)))
            tip=at(143 if rear else 3,[0,0,0])
            opposite=at(3 if rear else 143,[0,0,0])
            dx=tip[:,0]-mats[:,0,0,3]
            fastest=int(np.argmax(np.abs(np.diff(dx))))
            assert p<=fastest<q
            results=[]
            for left,right,group in [(a,b,4 if rear else 29),(p,q,14 if rear else 29)]:
                num,off=u('<2I',hts,16+group*8)
                def gap(point):
                    out=[]
                    for pos in range(off,off+48*num,48):
                        k,l,kind,r=u('<3H6xf',hts,pos)
                        assert kind in (0,2)
                        begin=at(k,u('<3f',hts,pos+16))
                        end=at(l,u('<3f',hts,pos+32))if kind else begin
                        vec=end-begin
                        w=((point-begin)*vec).sum(1)/np.maximum((vec*vec).sum(1),1.e-6)
                        nearest=begin+np.clip(w,0,1)[:,None]*vec
                        out.append(np.linalg.norm(point-nearest,axis=1)-r)
                    return np.min(out,axis=0)[left:right]
                if left==p:
                    right=recovery
                    terminal=gap(tip)
                    # The end is selected by geometry, only if the
                    # remaining poses lie past the terminal capsule.
                    assert np.all(terminal[q-p:]>0)
                    right=q
                assert np.max(gap(tip))<=0
                assert np.min(gap(opposite))>0
                count+=right-left
                results.append(round(np.ptp(dx[left:right])*.7))
            print(f'PASS 0x{512+slot:x} covers the {"tail" if rear else "head"} on both passes. Sideways travel at 0.70 scale {results[0]} and {results[1]} units. Fastest lateral step at frame {fastest}.')
    print(f'PASS All {count} active samples fall inside the retimed MH3U windows. The terminal joint is inside the selected shapes and the opposite end is outside in every sample.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('patch',type=Path)
    exercise(p.parse_args().patch)
