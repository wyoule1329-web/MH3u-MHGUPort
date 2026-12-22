"""Read the shipped references back from the update."""
from validate2 import *
import zlib, json
def check():
    with zipfile.ZipFile(PACK)as z0:
        files={n[len(ROOT):]:z0.read(n)for n in z0.namelist()}
    class Overlay(Merge):
        def read(self,n):
            rel=n[len(ROOT):]
            return files[rel] if rel in files else get(rel)
    d=f.Data(Overlay(),gu,CAFE)
    assert d.limits['HN_MonsterListMsg']==259
    assert d.limits['monsterName']==293
    suits=d.existing('armorSeriesData')
    assert [f.h(b,11)for b in suits[-4:]]==equip.ARM
    weapons=set()
    for k,lines in LINES.items():
        base=d.existing(f'weapon{k:02}BaseData')[-len(lines)*2:]
        for j,(typ,*_) in enumerate(lines):
            model=equip.MODEL[k,typ]
            assert all(f.h(b,4)==model for b in base[2*j:2*j+2])
            weapons.add(NX+f'arc/weapon/w{k:02}/{model:03}.arc')
    suits={NX+f'arc/player/com/{s}/{i}/{p}.arc'for s in 'mf'for i in equip.ARM for p in equip.PART}
    assert len(suits)==40 and len(weapons)==6
    models=0;verts=0;hits=0
    for name in sorted(suits|weapons|{NX+'arc/enemy/em085_13.arc',NX+'arc/enemy/ems034_13.arc'}):
        rows={(n,t):b for n,t,b in arc(files[name])}
        for (n,t),b in rows.items():
            if n.startswith('effect/'):continue
            if t==MRL:
                for i in range(f.u(b,12)):
                    start=f.u(b,20)+76*i
                    if f.u(b,start)==TEX:
                        ref=f.cstr(b,start+12).replace('\\','/')
                        assert (ref,TEX) in rows,(name,ref)
            if t!=MOD:continue
            m=mod.parse(b);mat=rows[n,MRL]
            keys={f.u(mat,f.u(mat,24)+60*j+4)for j in range(f.u(mat,8))}
            assert all((zlib.crc32(x.encode())^0xffffffff)in keys for x in m['material_names'])
            assert m['dataEnd']==len(b)-4
            models+=1
            for x in m['mesh_list']:
                assert x['material']<len(keys)
                if x['stride']!=28:continue
                assert (x['drawMode']==0xe4c0)==(x['group']==100),(n,x['group'],hex(x['drawMode']))
                q=x['vertexStart']
                vb=np.frombuffer(m['vb'],'u1',x['numVertices']*28,x['streamOff']+q*28).reshape(-1,28)
                ix=np.frombuffer(m['ib'],'<u2',x['numIndices'],x['indexStart']*2)
                ix=ix[ix!=65535]
                assert ix.min()>=q and ix.max()<q+len(vb)
                assert vb[:,16:20].max()<m['bones']
                assert np.isfinite(vb[:,20:].copy().view('<f2')).all()
                verts+=len(vb)
    print('40 armor archives and 6 weapon lines resolved. Including the raptors, checked',models,'model bindings and',verts,'skinned vertices.')
    rows={(n,t):b for n,t,b in arc(files[NX+'arc/enemy/em047_13.arc'])}
    efl=0
    for n,t,b in mon('em047_00'):
        data=rows[n,t]
        if t==EFL and n.startswith('effect/em/em047/'):
            assert b!=data
            efl+=1
        if b.startswith(b'HDS\0'):
            for i in range(16,len(b),56):
                assert data[i+12:i+18]==bytes.fromhex('010000000200') and data[i+24]>0
                hits+=1
        if n.endswith('_attackdata'):
            assert not any(data[i+12]==17 for i in range(16,len(b),32))
        if n=='effect/pel/em/em047_00u':
            p=dict(pel(data))
            for k in [0,1,2,30,31,32,34]:
                linked=p[2,k][0];assert linked.startswith('effect/em/em016/')
                for key in re.findall(rb'effect\\[A-Za-z_0-9\\]+',rows[linked,EFL]):
                    assert any(key.decode().replace('\\','/')==x for x,y in rows)
    assert efl==13 and hits==5
    print('13 private effect files changed. Seven projectile effect IDs, five poison hit records and external references passed.')
    for name in ['em085_13','ems034_13']:
        n=NX+'arc/enemy/'+name+'.arc'
        def light(body):
            a=np.array(tex.decode(next(b for n,t,b in arc(body) if n.startswith('enemy/')and n.endswith('_BM'))))
            return a[:,:,:3].mean()
        v1=light(zipfile.ZipFile('VenomHunts.zip').read(ROOT+n))
        v2=light(files[n])
        assert .4<v2/v1<.76
        print(name,'V2/V1 mean base-color ratio',round(v2/v1,3))
    print('Confirmed V2',sha256(PACK.read_bytes()).hexdigest())
if __name__=='__main__':check()
