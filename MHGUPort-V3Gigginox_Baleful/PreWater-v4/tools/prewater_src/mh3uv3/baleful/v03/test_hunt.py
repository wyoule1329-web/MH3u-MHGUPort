"""Test the installed ARM mod against normal and forced attack materials.

This simulates game calls, not the full renderer or monster AI. The forced
substitution in the test is a stress case, not a trace captured from Suyu.
"""
from pathlib import Path
from battlecheck import Battle, reg, A, REC, MATS
from harness14 import MAIN
from repair import BALEFUL, REGULAR, ENTRY, read, clips, tag
from arcpack import read as arc


def validate(h, bits, enraged, pattern, forced):
    slot = {1<<17:1,1<<16:0}[bits & 0x30000]
    shown = h.u(MATS+4*slot)
    managed = h.objects[1]
    # The two fixed maps are 1 (rage) and 4 (calm).
    j = h.u(managed+0x68)&65535
    assert 0<=j<len(h.clips)
    name,selected = h.clips[j]
    assert name==tag('G2R' if enraged else 'G2N')
    assert selected==(1 if enraged else 4)
    assert (1 if shown==h.objects[0] else selected)==(1 if enraged else 4)
    assert h.seen()==(h.dark if enraged else h.calm)
    assert all(h.u(s+8)==1 for s in h.objects)
    for i,group in enumerate((1,6,11)):
        broken = bool(pattern&(1<<i))
        assert bool(bits & (1<<group)) != broken
        assert bool(bits & (1<<(group+2))) == broken
    if not forced:
        h.confirm(bool(enraged))


def exercise(root, qid, actor, file, offset):
    reg.DATA = offset
    obj = (root/file).read_bytes()
    h = Battle((root/'exefs/subsdk1').read_bytes(),obj)
    mrl = arc(obj)[1][5][2]
    extra = clips(mrl,ENTRY.unpack_from(mrl,560+4*60))
    forced = [(name,read('<I',tracks[0],12)[0]) for frames,flags,name,tracks in extra]
    normal = h.clips
    cases = [0,0]
    for late in (False,True):
        for pattern in range(8):
            for initial in (0,1):
                h.load()
                h.clips = normal
                for i,part in enumerate((6,0,7)):
                    h.cpu.mem_write(REC+0x3bc+12*part,bytes([2 if pattern&(1<<i) else 1]))
                # Start with either orientation of the v2 material pair.
                for state,overlay in [(initial,False),(initial,True),(1-initial,True),
                                      (initial,True),(0,False),(1,False),(0,False)]:
                    managed = h.objects[1]
                    h.clips = forced if overlay else normal
                    h.w(managed+0x18,((4 if overlay else 3)<<22)|0x80000765)
                    # An attack has just requested a native clip before
                    # the mod's next early or late material pass.
                    h.w(managed+0x68,pattern%3 if overlay else 65535)
                    bits = h.frame(late,state,actor=actor,q=qid)
                    validate(h,bits,bool(state),pattern,overlay)
                    cases[overlay]+=1
    print('PASS',qid,'normal frames',cases[0],'forced alternate frames',cases[1],
          'both material orientations, 8 break combinations, recovery and hitzones')


if __name__ == '__main__':
    import sys
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'Patch')
    exercise(path,11162,3075,REGULAR,0x178f40)
    exercise(path,11163,3331,BALEFUL,0x173200)
