from pathlib import Path
d=Path('Coastal-Volcano-v3/src')
f=d/'lava.py';s=f.read_text().replace('7: [((1490,390,-6010),1500,4910,1.04),((2810,320,-560),1750,4920,.94)]','7: [((1490,140,-6010),270,1530,.235),((2810,130,-560),280,1640,.215)]')
s=s.replace('hot=a in (4,7,8,9)','hot=a in (4,8,9)')
s=s.replace("            setv('mColor',(gain,.355*gain,.072*gain,0.))", """            setv('mColor',(gain,.52*gain,.25*gain,0.) if a==7 else (gain,.355*gain,.072*gain,0.))""")
s=s.replace("        elif name=='AmbientLight':","""        elif a==7 and name=='AmbientLight':
            setv('mColor',(.465,.442,.415,0.))
        elif a==7 and name=='ColorFog':
            setv('mStart',2100.);setv('mEnd',9650.)
            setv('mColor',(.314,.235,.157,0.));setv('mDensity',.09)
        elif name=='AmbientLight':""")
s=s.replace("    if a==0 and k=='yougan':return 'fall'", """    if a==0 and k=='yougan':return 'omit'""")
s=s.replace('    # The coast has real sea water and cooled, cracked rock. Only the\n    # volcano on the far side of the camp is an active lava layer.',"""    # The Wii U additive cards span most of the skyline. They cannot
    # be rendered as transparent GU falls. Keep the actual crater art.""")
s=s.replace('        role=material(a,k,nm,bl,c)',"""        if a==0 and k in ('sora','sora01','hinoko'):continue
        if a==0 and sky:
            path=next(t for t in remap if t.endswith('-sora_BM'))
            uv=uv*[5.,2.5]
            level=np.clip(p[:,1:2]/8900,0,1)
            c[:,:3]=np.rint([88,90,98]-level*[16,19,24])
        if a==7 and k=='b35':continue
        role=material(a,k,nm,bl,c)""")
s=s.replace("if a in (0,1,2,3) and k in ('magma','magma2','kazan','m05a00d-b06'):","if a in (1,2,3) and k in ('magma','magma2','kazan','m05a00d-b06'):")
s=s.replace("                bank.append((p,c))", """                bank.append((p,c,k))""").replace("for p,c in bank:","for p,c,k in bank:")
s=s.replace("            c[:,:3]=np.rint(rgb).clip(0,127)", """            if a==7:
                # Keep crack highlights, with a narrow warm spill at the edge.
                base=c[:,:3].astype(float)
                lum=base@[.299,.587,.114]
                neutral=base*.23+lum[:,None]*.77
                rgb=neutral*[.885,.992,1.025]+np.exp(-(dist/590.)**2)*[7.,3.,.5]
            c[:,:3]=np.rint(rgb).clip(0,127)""")
f.write_text(s)
f=d/'scene.py'
s=f.read_text().replace('            if a==3 and \'yougan3_BM\' in path:',"""            if a==0:
                k=path.split('/')[-1].replace('m05a00d-t-','').removesuffix('_BM')
                if k in ('kazan-enkei2_a','kazan-enkei2_b','kazan-enkei'):
                    colors[:,:3]=np.rint(rgb*[.58,.65,.76]+[18,17,17]).clip(0,75)
                if k=='kazan':
                    colors[:,:3]=np.rint(rgb*[1.08,1.02,.99]+[35,28,21]).clip(0,119)
                if k=='m05a00d-b06':
                    colors[:,:3]=np.rint(rgb*[.56,.61,.61])
                    colors[:,3]//=2
                if k=='umi':colors[:,:3]=[70,72,79]
                if k=='enkeijimen':colors[:,:3]=[53,53,54]
                far=r>6800
                delta=r[far]-6800.
                p[far]*=((6800.+11500.*delta/(delta+11500.))/r[far])[:,None]
                yield False,name,path,blend,p,normal,uv,colors,idx
                continue
            if a==3 and 'yougan3_BM' in path:""")
f.write_text(s)
