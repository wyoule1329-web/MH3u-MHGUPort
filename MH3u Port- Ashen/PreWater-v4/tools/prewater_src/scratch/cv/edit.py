from pathlib import Path
s=Path('Coastal-Volcano/src')
def old(f):return Path('Sandy-Plains-v8/src/'+f+'.py').read_text()
def save(f,v):(s/(f+'.py')).write_text(v)
f=(s/'fields.py').read_text().split('    attr=np.frombuffer')[0]
f+="""
    for j in range(p):
        begin,count=struct.unpack_from('>IH',b,84+80*j+52)
        vo,nv=struct.unpack_from('>IH',b,84+80*j+60)
        selection=idx[begin:begin+count,:3]
        assert selection.max()<nv
        selection+=vo
"""
f+='    attr=np.frombuffer'+old('fields').split('    attr=np.frombuffer')[1].split('# Internal Wii')[0]
save('fields',f)
sc=old('scene').replace('m02','m05').replace('stage/m40d','stage/m42d')
i=sc.index('            # First-frame');j=sc.index('            assert not np.any',i)
sc=sc[:i]+"""            if key=='m05-s00':continue # transient effects without a stage placement
            assert len(placements[n])==1,n
            props=placements[n][0]
"""+sc[j:]
sc=sc.replace('            if horizon.distant(a,p):continue','').replace('a in (0,1,2,3,4,6,7,8)','a in (0,1,2,3,4,7)').replace('a in (0,5,6,7)','a in (0,1,2,3,4,7)').replace('if sun and a!=1','if sun')
sc=sc[:sc.index('def scene(a,read)')]
save('scene',sc)
g=old('gather').replace('m002','m005').replace('0xfba38c,22','0xfbc7e8,25').replace('0xfba3e8,24','0xfbcb0c,26').replace('SUB={',"SUB={'Tru Armor Sphere':'True Armor Sphere','Killer Beetle':'Shiny Beetle',")
save('gather',g)
