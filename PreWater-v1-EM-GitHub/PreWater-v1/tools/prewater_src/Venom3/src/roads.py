from workshop import *
import lanes,waypoint,patrol5,navigation,crater
COM=NX+'loc/arc/stage/map_com/m42.arc'
v.FAM[45]=45
v.SCRIPTS[45]=(1,6)
v.IDENT[45]=(0x255,85)
v.OWNERS[45]='great_baggi'
v.H[45]=(11156,'Great Wroggi',1,6,7,11)
# MH3U's first loop through room 5 with the same corridor around
# the tall pillar as the Volvidon patrol. Indexed in the Wii U list.
patrol5.PLAN[45]=[(2645,3306),(1890,2260),(1676,1526),(1120,600),(80,152),(-655,-250),(-1094,-838),(-655,-250),(80,152),(1120,600),(1676,1526),(1890,2260)]
def times():
    b=next(b for n,t,b in mon('em016_00')if t==v.TYPES['map_info'])
    return [struct.unpack_from('<3H',b,20+8*86+i*6) for i in range(1,13)if f.h(b,20+8*86+i*6)]
def network(a,b):
    w=waypoint.parse(b)
    ns=w['nodes']
    pts=[np.array(n['pos'])for n in ns]
    edges={tuple(sorted((n['id'],i)))for n in ns for i,*_ in n['links']}
    for p in v.patrol(45,a):
        if any(lanes.dist(p,t)<60 for t in pts):continue
        js=[]
        for j in sorted(range(len(pts)),key=lambda i:lanes.dist(p,pts[i])):
            if not navigation.visible(a,p,pts[j]) or not lanes.clear(a,p,pts[j],70):continue
            if a==4 and not patrol5.safe(p,pts[j]):continue
            js.append(j)
            if len(js)==2:break
        assert js,(a,p)
        edges.update((j,len(pts)) for j in js)
        pts.append(p)
    print('Area',DISPLAY[a],'patrol points',len(v.patrol(45,a)),'new nodes',len(pts)-len(ns))
    return waypoint.build(waypoint.make(pts,sorted(edges)))
def common():
    rows=[]
    adj=v.links(45)
    for n,t,b in arc(get(COM)):
        if n.startswith('stage/_way_point/map05/m05a') and int(n[-2:]) in adj:b=network(int(n[-2:]),b)
        rows.append((n,t,b))
    for kind,t in v.TYPES.items():
        rows.append((v.routepath(45,kind),t,v.behavior(45,kind,v.template()[kind],times())))
    return pack(rows)
if __name__=='__main__':print(len(common()))
