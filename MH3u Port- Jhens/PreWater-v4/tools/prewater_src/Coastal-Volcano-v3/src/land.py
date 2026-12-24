from fields import *
import sbc,gather,re,navigation
from port import arc
def collision(template,a,wall,shell):
    cafe=sb(a,wall)
    parts,ng,na,nb,nc=struct.unpack_from('>HHIII',cafe,16)
    head=0xa4+80*(parts-1)
    vo=np.zeros(nb,int);fo=np.zeros(na,int)
    for j in range(parts):
        start,length=struct.unpack_from('>IH',cafe,84+j*80+44)
        tri,ntri=struct.unpack_from('>IH',cafe,84+j*80+52)
        vertices,nvert=struct.unpack_from('>IH',cafe,84+j*80+60)
        vo[tri:tri+ntri]=vertices
        fo[start:start+length]=tri
    assert cafe[head+28*na:head+4+28*na]==b'CHVB'
    s=sbc.parse(template)
    assert len(s['parts'])==1 and s['parts'][0]['id']==0
    p=s['parts'][0]
    o=head+28*na+176
    tris=bytearray()
    for i in range(nb):
        x,y,z,i0,i1,i2,g,_,e,_=struct.unpack_from('>3f4HI4sI',cafe,o+32*i)
        i0+=vo[i];i1+=vo[i];i2+=vo[i]
        assert max(i0,i1,i2)<nc and g<ng
        tris+=struct.pack('<3f4HI4sI',x,y,z,i0,i1,i2,g,0,e,0)
    o+=nb*32
    verts=np.frombuffer(cafe,'>f4',nc*4,o).reshape(-1,4).astype('<f4')
    verts[:,3]=0
    groups=bytearray()
    for attr,_,surface,layer,*_ in geom(a,wall)[2].tolist():
        # Convert Cafe's wall, apron and shell masks to the equivalent
        # stage-05 group words. Never copy an embedded platform pointer.
        k=attr&65535
        if shell:
            mask,mat=0x3f,1
        elif wall:
            mask=(k&63)|64 if k&0x400 else k&63
            if mask not in (0,0x3f,0x40,0x51,0x55,0x5d,0x53,0x50,0x7b,0x7e,0x77,0x73):
                mask=0x40 if k&0x400 else 0
            mat=0
        else:
            mask=0x7b if surface&0x8000 else (4 if k==4 else 0)
            mat=0x1000000|(layer&1)<<8|{1:1,2:2,3:3,4:4,5:5,13:8,14:10,17:12}.get(surface&255,2)
        groups+=struct.pack('<8I',0x2000000|mask,mat,1,0,0,0,sbc.GU_GROUP_W6,0)
    o+=16*nc+32*ng
    polys=bytearray()
    for i in range(na):
        t0,t1,order,g=struct.unpack_from('>HH4sH',cafe,o+10*i)
        t0+=fo[i]
        if t1!=65535:t1+=fo[i]
        polys+=struct.pack('<HH4sH',t0,t1,order,g)
    assert cafe[o+10*na:o+10*na+4]==b'ocrg'
    s.update(nA=na,nB=nb,nC=nc,nG=ng,tris=bytes(tris),verts=verts.tobytes(),groups=bytes(groups),polys=bytes(polys))
    p['pairs']=(0,na,0,nb,0,nc)
    s['bbox']=p['bbox']=np.stack([verts.min(0),verts.max(0)]).astype('<f4').tobytes()
    tree=bytearray(s['bvh']['raw'])
    assert tree[64]&16
    tree[16:48]=s['bbox']
    np.frombuffer(tree,'<f4',24,80).reshape(6,4)[:,0]=np.frombuffer(s['bbox'],'<f4').reshape(2,4)[:,:3].ravel()
    s['bvh']['raw']=tree
    s['aabb']=sbc.build_aabbs(s)
    orig=np.frombuffer(cafe,'>f4',na*7,head).reshape(-1,7)
    new=np.frombuffer(s['aabb'],'<f4',na*7).reshape(-1,7)
    for k in (0,4):assert np.allclose(orig[:,k:k+3],new[:,k:k+3],atol=.003),a
    s['grids']=[sbc.build_grid(s,0,*sbc.grid_dims(p['bbox'],300))]
    out=sbc.write_gu(s)
    assert sbc.write_gu(sbc.parse(out))==out
    return out
def sis(a,ref,edges):
    pts=[];exits=[];arr=[]
    if a==0:
        for area,p,rx,ry,r,h,k,n,m,model,action in gather.fixed((CAFE/'pop/m005_000000_c_pop.pop').read_bytes()):
            if area:continue
            kind={6:1,10:2,8:0}[action]
            h0=floor(0,p)
            pts.append(struct.pack('<I3fHHff',0,p[0],h0,p[2],kind,round(ry*65536/360)%65536,max(225,r),max(h,300)))
        pts.sort(key=lambda b:b[16])
        arr.append(struct.pack('<I3fBBH',0,*ref,0,255,0x4b00))
    for u,d,p,r,h,to,yaw in edges:
        if a==u:exits.append(struct.pack('<I3fBBHff',0,*p,0,d,0,r,h))
        if a==d and all(b[17]!=u for b in arr):arr.append(struct.pack('<I3fBBH',0,*to,0,u,yaw))
    return struct.pack('<4sI3fI',b'SIS\0',6,*ref,0)+b''.join(struct.pack('<I',len(x))+b''.join(x) for x in [pts,exits,arr,[]])
def temperatures(elf):
    # 64-byte Cafe area records for the daytime and night-time variants,
    # pointed to by the stage's two arrays. Slot 0 is camp.
    result=[]
    for a in range(COUNT):
        addr,=struct.unpack_from('>I',elf,0xfb0650+4*a)
        row=addr-0x10000000+0xde4360
        result.append({0:0,1:1,3:2}[elf[row+52]])
    assert sorted(DISPLAY[a] for a,v in enumerate(result) if v)==[5,6,7,8,9,10]
    return result

def common(read):
    elf=ELF.read_bytes()
    base=list(arc(read('loc/arc/stage/map_com/m32.arc')))
    out=[];refs=references(elf);edges=list(paths(elf))
    donors={n.split('/')[-1]:b for n,t,b in base if t==sbc.T_SBC}
    for n,t,d in base:
        if 'm05a11' in n:
            if t==0x65375d5:d=sis(11,(0,0,0),[])
        elif t==sbc.T_SBC:
            a=int(re.search(r'm05a(\d\d)',n)[1])
            key=n.split('/')[-1].replace(f'a{a:02}d','a01d')
            if n.endswith('-cam'):
                d=donors['m05a01d-a-cam']
            else:d=collision(donors[key],a,'w00' in key,'shell' in key)
        elif t==0x65375d5:
            a=int(re.search(r'm05a(\d\d)',n)[1])
            d=sis(a,refs[a],edges)
        elif t==0x6ff78212:
            d=bytearray(d)
            climate=temperatures(elf)
            for a,(x,z) in enumerate(centers(elf)):
                struct.pack_into('<iiI3hH',d,8+20*a,round(x),round(z),10000|(climate[a]<<16),*map(round,refs[a]),0)
        elif t==0x5f36b659:d=navigation.local(int(n[-2:]))
        elif t==0x2dd067f:d=d[:4]+bytes(4)  # Disable the Dunes breakable objects.
        elif t==0x52776ab1:d=gather.spots()
        elif t==0x25fd693f:d=gather.loot(elf)
        out.append((n,t,d))
    return pack(out)
