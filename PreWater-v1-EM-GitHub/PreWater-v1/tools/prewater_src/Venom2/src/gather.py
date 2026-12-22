from catalogue import *
import collections
SUB={'Tru Armor Sphere':'True Armor Sphere','Killer Beetle':'Shiny Beetle','Hvy Armor Sphere':'Heavy Armor Sphere','Hrd Armor Sphere':'Hard Armor Sphere','Bone':'Mystery Bone',
     'Bughopper':'Stinkhopper','Golden Bone':'Fossilized Bone','Cactus Flower':'King Cactus'}
def table(items):
    body=bytearray()
    header=bytearray()
    for n,records in items:
        header.extend(struct.pack('<II',8*len(items)+len(body),n))
        body.extend(records)
    return bytes(header+body)
def pools(elf):
    names=threeitems();gu=itemnames()
    for addr,count in ((0xfbc7e8,25),(0xfbcb0c,26)):
        allrows=[]
        for i in range(count):
            o=struct.unpack_from('>I',elf,addr+i*4)[0]-0x10000000+0xde4360
            weights=collections.Counter()
            while True:
                w,idx=struct.unpack_from('>HH',elf,o);o+=4
                if w==65535:break
                name=names[idx]
                if w:weights[gu.index(SUB.get(name,name))]+=w
            assert sum(weights.values())==100,(i,weights)
            entries=b''.join(struct.pack('<BBH',w,1,k) for k,w in weights.items())+b'\xff\0\0\0'
            allrows.append((len(weights),entries))
        yield count,table(allrows)
def loot(elf):
    (n,a),(m,b)=pools(elf)
    return struct.pack('<4s8I',b'IPL\0',8195,len(a+b),0,n,len(a),len(a),m,len(b))+a+b
def fixed(b):
    assert b[:4]==b'\0SFX'
    for o in range(0x465,len(b),128):
        assert b[o:o+2]==b'\x80\x02' and b[o+13]
        yield b[o+19],struct.unpack_from('>3f',b,o+24),struct.unpack_from('>3f',b,o+44)[0],struct.unpack_from('>f',b,o+52)[0],struct.unpack_from('>f',b,o+92)[0],struct.unpack_from('>f',b,o+100)[0],b[o+69],b[o+81],b[o+87],b[o+108],b[o+113]
def icon(k,model):
    if k==4:return 3,21+(model in (13,14,16,17))
    if k==3:return 2,9+(model in (9,10))
    return 0,{0:0,1:1,2:3,3:5,4:5,5:7,6:7,7:3,8:4,9:9}.get(model,3)
def point(a,p,rx,ry,r,h):
    x,y,z=p
    fy=floor(a,p)
    y=fy+3 if abs(fy-y)>65 else y
    return struct.pack('<5fHH',x,y,z,r,h,round(rx*65536/360)%65536,round(ry*65536/360)%65536)
def pop():
    fs=[[] for _ in range(12)]
    rs=[[] for _ in range(12)]
    for a,p,rx,ry,r,h,k,n,m,model,action in fixed((CAFE/'pop/m005_000004_f_pop.pop').read_bytes()):
        act,ic=icon(action,model)
        if k==4:ic=0
        fs[a].append(struct.pack('<I',k-1)+point(a,p,rx,ry,r,h)+bytes([n,m,act,ic,int(ic==0),0,0,0]))
    b=(CAFE/'pop/m005_000004_r_pop.pop').read_bytes()
    for o in range(0x545,len(b),1148):
        assert b[o:o+2]==b'\x80\x02'
        a=b[o+19];coords=[];opts=[]
        for j in range(o+24,o+664,80):
            if not b[j+13]:continue
            p=struct.unpack_from('>3f',b,j+24)
            rx,ry,r,h=[struct.unpack_from('>f',b,j+q)[0] for q in [44,52,68,76]]
            coords.append(point(a,p,rx,ry,r,h)+bytes(4))
        for j in range(o+668,o+1148,60):
            if not b[j+13]:continue
            w,k,model,action,n,m=[b[j+q] for q in [13,19,25,30,41,47]]
            act,ic=icon(action,model)
            if not act:ic=(1,2,7,8,3,4,5,6)[k-1]
            opts.append(bytes([w,k-1,n,m,act,ic]))
        assert sum(x[0] for x in opts)==100
        rs[a].append((coords,opts))
    return fs,rs
def nested(groups):
    # GU stores offsets relative to each entire section.
    head=bytearray(96);body=bytearray()
    for a,groups_a in enumerate(groups):
        struct.pack_into('<II',head,8*a,96+len(body),len(groups_a))
        start=len(body);body.extend(bytes(8*len(groups_a)))
        for g,rows in enumerate(groups_a):
            struct.pack_into('<II',body,start+g*8,len(body)+96,len(rows))
            body.extend(b''.join(rows))
    return bytes(head+body)
def spots():
    fs,rs=pop()
    a=table([(len(f),b''.join(f)) for f in fs])
    b,c=[nested([[r[i] for r in area] for area in rs]) for i in (0,1)]
    return struct.pack('<4s12I',b'IPS\0',8195,12,len(a+b+c),0,0,len(a),len(a),0,len(b),len(a+b),0,len(c))+a+b+c
