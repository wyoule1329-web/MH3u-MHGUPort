from pathlib import Path
root=Path('Venom2/src')
p=root/'creatures.py'
s=p.read_text().replace('mat=1 if m==45 else 0','mat=0').replace('opts=(0x101 if m==45 else 1)|(max(3,weights)<<3)|(28<<16)|((4 if m==45 else 0x44)<<24)','opts=(0x101 if m==45 else 1)|(max(3,weights)<<3)|(28<<16)|(0x44<<24)')
s=s.replace("    struct.pack_into('<4I',head,12",'''    if m==45:
        # Use the GU opaque raptor body shader confirmed in the small
        # actor. One material, including eyes and the poison sac.
        mo=f.u(head,44)
        head[mo:]=b'XfB_0__m00_body'.ljust(128,b'\\0')
        ox1=len(head)
        struct.pack_into('<H',head,10,1)
        struct.pack_into('<I',head,48,ox1)
        struct.pack_into('<4f',head,64,0.,-120.,-136.,565.)
    struct.pack_into('<4I',head,12''').replace('assert d[132:ox1]==result[132:ox1]','assert d[132:f.u(d,44)]==result[132:f.u(d,44)]')
s=s.replace('        if t==MOD and n.endswith', '''        if t==MRL and n.endswith('/'+name) and m!=56:
            b=bytearray(next(data for key,kind,data in mon('ems034_00') if kind==MRL and key.startswith('enemy/')))
            assert len(b)==976 and struct.unpack_from('<4f',b,832)[:3]==(.5,.5,.5)
            struct.pack_into('<4f',b,832,.085,.085,.085,16.)
            b[40:104]=(n.replace('/','\\\\')+'_BM').encode().ljust(64,b'\\0')
            b=bytes(b)
        if t==MOD and n.endswith''')
p.write_text(s)
p=root/'journal.py'
s=p.read_text().replace('        import inspect\n        yield NX+path,out','''        w,h,bpp,bh,off,length=tex.gu_layout(len(sheet),len(sheet),1,'bc3')[0]
        assert len(out)==len(d)==length+24
        keep=tex.deswizzle(d[24:],w,h,bpp,bh)
        new=tex.deswizzle(out[24:],w,h,bpp,bh)
        for *_,cell in NEW:
            dx,dy=cell%7*step//4,cell//7*step//4
            keep[dy:dy+step//4,dx:dx+step//4]=new[dy:dy+step//4,dx:dx+step//4]
        yield NX+path,d[:24]+tex.swizzle(keep,bpp,bh)''')
p.write_text(s)
p=root/'assess.py'
s=p.read_text().replace('assert len(files)==27','assert len(files)==75').replace('=={f.SUB,f.IPS,f.TUNDRA,COM}','=={f.SUB,f.IPS,f.TUNDRA,COM,NX+"mhgu_de/micon_sd.tex",NX+"mhgu_de/micon_hd.tex"}')
p.write_text(s)
