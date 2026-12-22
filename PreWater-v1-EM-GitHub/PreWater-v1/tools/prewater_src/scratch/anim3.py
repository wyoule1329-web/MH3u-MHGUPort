from pathlib import Path
p=Path('Lucent-v3/src/tower.py')
s=p.read_text()
s=s.replace('        if mat==44:', '''        # Very dark stars and additive sky sheets on Cafe. A normal
        # alpha pass needs a lower weight to prevent dark seams.
        if camp and mat in (0,1,2,3,4,5,11,35):
            colors[:,3]=(colors[:,3]*.26).astype('u1')
        if mat==44:''')
s=s.replace('def library(gu,mats):','def library(gu,mats,durations):')
s=s.replace('    for name,path,blend in mats:', '''    tail=bytearray()
    end=len(out)+860*len(mats)
    for name,path,blend in mats:''')
s=s.replace("        w=list(struct.unpack_from('<15I',gu,mo+60*(2 if blend else 0)))\n        assert w[2]==800 and w[12]==0", """        fog='GSM_HQ' in path
        donor=9 if fog else (2 if blend else 0)
        w=list(struct.unpack_from('<15I',gu,mo+60*donor))
        assert w[2]==800 and w[12]==(92 if fog else 0)""")
s=s.replace("        w[14]=0\n", """        if fog:
            # GU's own animated cloud material. Keep the original
            # period of each Cafe mist layer and loop one UV tile.
            anim=bytearray(gu[w[14]:w[14]+w[12]])
            for offset in (8,68):
                assert struct.unpack_from('<I',anim,offset)[0]==1500
                struct.pack_into('<I',anim,offset,durations[namehash(name)])
            tail.extend(bytes(-(end+len(tail))%16))
            w[14]=end+len(tail)
            tail.extend(anim)
        else:w[14]=0
""")
s=s.replace('return out+entries+blocks','return out+entries+blocks+tail')
s=s.replace('    cooked={}',"""    d=source(src,MRL)
    mo=struct.unpack_from('>I',d,24)[0]
    durations={}
    for i in range(struct.unpack_from('>I',d,8)[0]):
        w=struct.unpack_from('>15I',d,mo+60*i)
        if w[12]:durations[w[1]]=struct.unpack_from('>I',d,w[14]+8)[0]
    cooked={}""").replace('else dst,MRL),mats)','else dst,MRL),mats,durations)')
s=s.replace("alpha*(.28 if 'kiri02' in n else .62)", "np.clip((alpha.astype(float)-103)*.74,0,104) if 'kiri02' in n else alpha*.57")
s=s.replace('d,32,-3730.,1.,-440.', 'd,32,-3200.,1.,-440.')
p.write_text(s)
