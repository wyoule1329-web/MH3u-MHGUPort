from pathlib import Path
s=Path('Coastal-Volcano/src')
p=s/'preview.py';x=p.read_text()
x=x.replace('    cards=[];traces=[];peaks=[]',"""    coords=['area,type,description,x,y,z']
    cards=[];traces=[];peaks=[]""")
x=x.replace('        cards.append', '''        markers=[]
        def dot(p,kind,desc):
            k,m,n=zoom[a]
            x,y=np.array(p)[::2]*128*k/10000+np.array([m,n])*2+128
            assert 0<=x<255 and 0<=y<255 and pics[a][round(y),round(x),3]>=64,(a,p)
            coords.append(','.join([str(i),kind,desc]+[str(round(float(j),2)) for j in p]))
            markers.append(f'<span class="pin {kind}" title="{desc}" style="left:{x/2.56:.2f}%;top:{y/2.56:.2f}%"></span>')
        for rec in fs[a]:
            dot(struct.unpack_from('<3f',rec,4),'fixed',{0:'Gather',2:'Mine',3:'Catch bugs'}[rec[30]])
        for j,(options,_) in enumerate(rs[a],1):
            for rec in options:dot(struct.unpack_from('<3f',rec),'possible','Random group '+str(j))
        for mob in tour.wildlife().get(a,[]):dot(mob[5:8],'animal',names[mob[0]])
        cards.append''')
x=x.replace('         <img class="inset" alt="Local map" src="{data(Image.fromarray(pics[a]),\'PNG\')}">','''         <div class="inset"><img alt="Local map" src="{data(Image.fromarray(pics[a]),'PNG')}">{''.join(markers)}</div>''')
x=x.replace('.inset{width:22%;align-self:flex-start}', '''.inset{position:relative;flex:0 0 34%;align-self:flex-start}.inset img{width:100%;display:block}
.pin{position:absolute;display:block;width:7%;aspect-ratio:1;transform:translate(-50%,-50%);border:1.5px solid #151719;border-radius:50%}.fixed{background:#ffe482}.possible{background:#94dcff}.animal{background:#ff85b0;border-radius:1px}.pin:hover{z-index:5;box-shadow:0 0 0 3px white}.key{display:flex;gap:12px;font-size:14px;flex-wrap:wrap}.key i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}.key i.animal{border-radius:1px}
#visible:checked~main .pin{display:none}#visible{accent-color:#ff8651}label{font-size:14px;cursor:pointer}''')
x=x.replace('<main>{', '''<div class="key"><span><i class="fixed"></i>Fixed gathering</span><span><i class="possible"></i>Random candidate</span><span><i class="animal"></i>Small monster</span></div><input type="checkbox" id="visible"><label for="visible">Hide guide markers</label><br><br>
    <main>{''')
x=x.replace('    dest.write_text(html)',"""    (dest.parent/'coordinates.csv').write_text('\\n'.join(coords)+'\\n')
    assert len(coords)==65
    dest.write_text(html)""")
p.write_text(x)
