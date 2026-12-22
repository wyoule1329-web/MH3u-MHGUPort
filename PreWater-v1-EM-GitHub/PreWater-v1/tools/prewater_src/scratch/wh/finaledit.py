from pathlib import Path
root=Path('Venom2/src')
p=root/'journal.py'
s=p.read_text()
s=s[:s.index('# Nine independently')]+'''# Exclude Apex variants and the two tail actors.
EXTRA=[(0x60d,13,'G Crimson Fatalis')]
'''+s[s.index('def notes():'):]
s=s.replace('#56\n    addrow','#24\n    addrow').replace('#169','#161').replace('=168 if addr==0x55ff3c else 169','=160 if addr==0x55ff3c else 161')
p.write_text(s)
p=root/'workshop.py';s=p.read_text();s=s[:s.index(',\n        "An Apex Rajang')]+s[s.index('\n    ]]*7)'):];p.write_text(s)
p=root/'validate2.py';s=p.read_text().replace('169','161').replace('168 if','160 if').replace('156*16,224','156*16,96').replace('9 DE variants','G Crimson Fatalis').replace("key.endswith('_tail') or","key.endswith('_tail') or key.startswith('apex_') or")
p.write_text(s)
p=root/'assess.py';p.write_text(p.read_text().replace("['monsterName']==301","['monsterName']==293"))
p=root/'equip.py';s=p.read_text().replace('        flags=row[3];st','''        # Cafe already tags its silhouette-only meshes with the GU
        # proxy code. Feed its 3DS equivalent to the E6 converter.
        if row[0]==0xe4c0:row[0]=0xe6c8
        flags=row[3];st''').replace("a=tex.parse(d);pic=resize(img,a['width'],a['height'])","""a=tex.parse(d)
            # Alpha is a separate shader mask, not coverage.
            from PIL import Image
            pic=np.stack([np.asarray(Image.fromarray(ch).resize((a['width'],a['height']),Image.Resampling.LANCZOS))for ch in img.transpose(2,0,1)],axis=2)""")
p.write_text(s)
p=root/'creatures.py'
s=p.read_text().replace('if group not in [0,2]:continue','if group not in [0,2,100]:continue')
s=s.replace('        p=a[:,:12]', '''        ix=np.frombuffer(b,'>u2',r[8],oi+2*r[7]).astype(int).reshape(-1,3)-r[4]
        assert ix.min()>=0 and ix.max()<len(a)
        if group==100:
            # Several Wii U shadow batches repeat the entire stream
            # with a different palette. Keep only referenced vertices.
            picked,indices=np.unique(ix.ravel(),return_inverse=True)
            a=a[picked];ix=indices.reshape(-1,3)
        p=a[:,:12]''')
s=s.replace("""        ix=np.frombuffer(b,'>u2',r[8],oi+2*r[7]).astype(int).reshape(-1,3)-r[4]
        assert ix.min()>=0 and ix.max()<len(p)""","        assert ix.min()>=0 and ix.max()<len(p)")
s=s.replace('0xefff,len(p),0xff000000|mat<<12|(100 if m==45 and len(descs) in [1,3] else 0)','0xe4c0 if group==100 else 0xefff,len(p),0xff000000|mat<<12|(100 if group==100 else 0)')
p.write_text(s)
p=root/'plume.py'
s=p.read_text().replace('        if t==EFL and n.startswith',"""        if t==TEX and n.startswith('effect/base/em047_00_'):
            import numpy as np
            from build import tex,encode
            a=np.array(tex.decode(b))
            brightness=a[:,:,:3].max(2).astype('f')
            a[:,:,:3]=(brightness[:,:,None]*np.array([.86,.40,1.])).astype('u1')
            b=encode(b,a)
        if t==EFL and n.startswith""")
p.write_text(s)
