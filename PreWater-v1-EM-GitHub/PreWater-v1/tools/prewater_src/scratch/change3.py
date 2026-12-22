from pathlib import Path
p=Path('Lucent-v3/src/tower.py')
s=Path('Lucent-v2/src/tower.py').read_text()
s=s.replace('def materials(d):','CAMP_OFFSET=np.array([10000.,0.,11400.],np.float32)\ndef materials(d,camp=False):').replace('nt==20 and nm==53','(nt,nm)==((22,37) if camp else (20,53))').replace('        assert a>>28','        if camp and not (a>>28==3 and 0<v<=nt):continue\n        assert a>>28')
s=s.replace('def meshes(d,refs):','def meshes(d,refs,camp=False):').replace(r"==(b'\0DOM',230,105,53,20317,62172,1)",r"==((b'\0DOM',230,57,37,15316,44457,1) if camp else (b'\0DOM',230,105,53,20317,62172,1))")
s=s.replace('        assert m[6]==0x59dc400b and m[8]%3==0 and m[5]==0','''        if camp and m[6]==0x82917009:
            assert m[1]==3 and m[2]>>8&4095==34
            continue
        assert m[6]==0x59dc400b and m[8]%3==0''')
s=s[:s.index('        # The old fog')]+s[s.index('        v=np.frombuffer'):]
s=s.replace('ov+28*m[4]', 'ov+m[5]+28*m[4]').replace("astype('<f4')-OFFSET","astype('<f4')-(CAMP_OFFSET if camp else OFFSET)")
s=s.replace('        if not sky:', '''        if camp:sky=mat<=12 or mat>=35
        if not sky:''')
s=s.replace('        if mat==44:', '''        if camp:blend=mat in (0,1,2,3,4,5,6,7,10,11,12,15,16,18,19,20,21,22,30,35,36)
        if 'GSM_HQ' in path:
            blend=True
            colors[:,:3]=127
        if mat==44:''')
s=s.replace('b,o,.16','b,o,.275').replace('2500. if key==b\'mStart\' else 15500.',"1600. if key==b'mStart' else 12800.")
s=s.replace('def scene(cafe,base):','''def mist_texture(n,d):
    import addrlib
    assert d[13]==3
    hdr=int.from_bytes(d[8:12],'big')
    assert (hdr>>13&8191,hdr&8191)==(128,128)
    s=addrlib.getSurfaceInfo(0x1a,128,128,1,1,4,0,0)
    q=addrlib.deswizzle(128,128,1,0x1a,0,1,s.tileMode,0,s.pitch,s.bpp,0,0,d[16:])
    rgba=np.frombuffer(q,np.uint8,count=65536).reshape(128,128,4).copy()
    alpha=rgba[:,:,3].copy()
    rgba[:,:,:3]=[179,203,234]
    rgba[:,:,3]=alpha*(.28 if 'kiri02' in n else .62)
    return rgba

def scene(cafe,base,arena=None):
    camp=arena is not None''')
s=s.replace("cafe/'arc/stage/m25/m25a01.arc'","cafe/('arc/stage/m25/m25a00.arc' if camp else 'arc/stage/m25/m25a01.arc')")
s=s.replace('materials(source(src,MRL))))','materials(source(src,MRL),camp),camp))')
s=s.replace('for sky in (False,True):','for sky in ((False,) if camp else (False,True)):').replace('if m[0]==sky','if camp or m[0]==sky').replace("and n.endswith('a00')==sky","and (camp or n.endswith('a00')==sky)").replace('library(source(dst,MRL),mats)','library(source(port.arc(arena) if camp else dst,MRL),mats)')
s=s.replace('        a=cafe_tex(d)',"        a=mist_texture(n,d) if 'GSM_HQ' in n else cafe_tex(d)").replace("d=cooked[n.endswith('a00')][t]","d=cooked[not camp and n.endswith('a00')][t]")
s=s.replace('iswall,shell):','iswall,shell,camp=False):\n    delta=CAMP_OFFSET if camp else OFFSET').replace('==(1,2) and cafe','==(1,6 if camp else 2) and cafe').replace('    assert max(groups)', '''    if camp:groups=(3,0,2,1,1,3) if iswall else (1,1,1,1,1,0)
    assert max(groups)''').replace('v[:,:3]-=OFFSET','v[:,:3]-=delta').replace('k:k+3]-OFFSET','k:k+3]-delta')
s=s.replace("    for n,t,d in port.arc(read(COMMON.replace('39.arc','34.arc'))):", """    base=list(port.arc(read(COMMON.replace('39.arc','34.arc'))))
    for n,t,d in base:
        if t==sbc.T_SBC and 'm18a00d-a-' in n:
            if n.endswith('-cam'):
                d=next(b for key,_,b in base if key.endswith('m18a01d-a-cam'))
            else:
                key=n.split('/')[-1].replace('m18','m13').removesuffix('-shell')
                d=collision(d,src[key],key.endswith('w00'),n.endswith('-shell'),True)
                changes+=1
        if n.endswith('m18a00d-info'):
            assert len(d)==116 and d[:4]==b'SIS\\0'
            d=bytearray(d)
            struct.pack_into('<3f',d,8,-252.,1.,164.)
            struct.pack_into('<3f',d,32,-3730.,1.,-440.)
            struct.pack_into('<H',d,46,0x4000)
            struct.pack_into('<3f',d,64,200.,-60.,960.)
            struct.pack_into('<2f',d,80,465.,1000.)
            struct.pack_into('<3f',d,96,-1700.,7.,50.)
            struct.pack_into('<H',d,110,0x3500)""")
s=s.replace('d,8,2000,-9300','d,8,0,-8800').replace("            struct.pack_into('<ii',d,28","            struct.pack_into('<3h',d,20,-1000,1,0)\n            struct.pack_into('<ii',d,28").replace('assert changes==4','assert changes==8')
s=s.replace('    whole=resize','    ct=a[124:252,181:309].copy()\n    ct[85:]=0\n    camp=resize(ct,256,256)\n    whole=resize').replace("area) if i else b","area) if i else patch(b,'HD_m18a00dn_BM_NOMIP',camp)")
p.write_text(s)
