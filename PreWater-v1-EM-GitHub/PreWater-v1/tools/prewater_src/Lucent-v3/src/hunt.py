"""Bind the GU Nargacuga command table to the Lucent branches from em061."""
import re,struct
import emc

def cafe(d):
    def pair(p): return struct.unpack_from('>II',d,p)
    assert d[:4]==b'\0CME' and pair(4)==(0x20110601,13)
    out=[]
    for g in range(13):
        n,p=pair(16+16*g)
        group=[]
        for i in range(n):
            size,o=pair(p+16*i)
            assert o+size<=len(d) and d[o+size-1]==255
            group.append(d[o:o+size])
        out.append(group)
    return out

# Only for the exact pinned em037 file. 0x92 selects a subspecies here.
# Guard the marker counts because script IDs elsewhere can also equal 0x92.
def choose(s):
    pieces=re.split(b'(\x92(?:\x01.|[\x00\x02\xff]))',s,flags=re.S)
    out=bytearray()
    frames=[]
    for j,t in enumerate(pieces):
        if j%2==0:
            if all(active for active,seen in frames):out.extend(t)
        elif t[1]==0:frames.append((False,False))
        elif t[1]==1:frames[-1]=(t[2]==2,frames[-1][1] or t[2]==2)
        elif t[1]==2:frames[-1]=(not frames[-1][1],True)
        else:frames.pop()
    assert not frames and out[-1]==255
    return bytes(out)

def command(gu,source):
    ver,g=emc.parse(gu)
    assert ver==0x20120804 and emc.build(g)==gu
    u=cafe(source)
    assert list(map(len,u[:2]))==[32,120] and list(map(len,g[:2]))==[46,197]
    assert sum(s.count(b'\x92\0') for l in g for s in l)==43
    # GU retains the Wii U 24/25/26 attack selectors in GU instruction widths.
    # Confirm their weighted choices, including repeated calls and their order.
    pairs=lambda s:re.findall(b'\x02\x01(.)\x14(.)',s,re.S)
    for i in (24,25,26):
        assert pairs(u[0][i])==pairs(g[0][i]) and len(pairs(u[0][i]))>15
    # Resolve only the shared selector, the original 120 actions and matching
    # helper groups. Leave GU-only action IDs and their variant logic alone.
    changed=[]
    for k,l in enumerate(u):
        for i,s in enumerate(l):
            if k==8 or (k==0 and i>0):continue
            if b'\x92\0' in g[k][i]:
                g[k][i]=choose(g[k][i])
                changed.append((k,i))
    assert len(changed)==31,len(changed)
    assert b'\x20\x16' in g[0][0] and g[0][22].endswith(b'\x20\x17\xff')
    for i in (24,25,26):assert bytes((32,i)) in g[0][23]
    assert g[1][9]==b'\x14\x72\xff'
    assert g[1][43].endswith(b'\0\x07\x4e\xff')
    assert all(g[1][i]==u[1][i] for i in range(110,117))
    # Group 8 differs even between the two Cafe Nargacuga archives. Keep
    # GU's prelude (wider local operand). Transcode the remaining 3U branches,
    # which only contain these common fixed-length instructions.
    s=u[8][0].split(b'\x24\x00',1)[1]
    assert s.endswith(b'\x24\xff\x0a\xff\xff')
    choices=s[:-3]
    pattern=b'(?:\x02\x01.|\x02[\x00\xff]|\x00\x02\x02|\x14.|[\x1c\x24][\x00\x02\xff])+'
    assert re.fullmatch(pattern,choices,re.S)
    assert all(i[0]<120 for i in re.findall(b'\x14(.)',choices,re.S))
    assert len(pairs(choices))==22
    g[8][0]=g[8][0].split(b'\x24\x00',1)[0]+b'\x24\x00'+choices+b'\xff'
    out=emc.build(g)
    assert emc.parse(out)==(ver,g)
    print('Lucent selectors and',len(changed),'bound scripts, shared weights:',[len(pairs(u[0][i])) for i in (24,25,26)])
    return out
