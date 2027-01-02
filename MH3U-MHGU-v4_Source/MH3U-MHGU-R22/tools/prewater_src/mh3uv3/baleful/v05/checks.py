from siegecheck import *
QID=11163
from isolate import read_v4, MODULE
import sys
old=extra(read_v4(Path(sys.argv[1]))[MODULE]);new=extra(d)
assert new==old and len(old)==42
print('PASS all 42 v4 extra quest entries retain their IDs, order and flags.')
c=cpu(d)
# Model the original module loader's global data pointers.
w(c,base+0x1bd454,base+0x1b1000);w(c,base+0x1b1000,main)
a=main+0x188ad90;w(c,a,mem+0xa000);w(c,a+0xa8,mem+0xc000)
def gate():return d[256+0x177f60:256+0x177f60+88]
def native():return list(struct.unpack("<44H",gate())[:-1])
# Only quest availability is simulated. There is no list manager, no
# cleared quest map, no prepopulated rank tab, and no saved items.
saved=[UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8]
def check(available,opened,quest=QID):
 w(c,main+0x188ae38,0)
 w(c,fr+8,quest);w(c,fr+4,mem);w(c,mem,0xabcdef77)
 c.reg_write(UC_ARM_REG_R0,fr)
 c.reg_write(UC_ARM_REG_SP,sp)
 for i,reg in enumerate(saved):c.reg_write(reg,i+0x1100)
 queries=[]
 def game(emu,pc,size,user):
  a=emu.reg_read(UC_ARM_REG_R0);b=emu.reg_read(UC_ARM_REG_R1)
  assert pc==main+0x3b2174 and a==0
  queries.append(b)
  emu.reg_write(UC_ARM_REG_R0,int(b in available))
  for r in (UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R12):emu.reg_write(r,0x12345678)
  emu.reg_write(UC_ARM_REG_PC,emu.reg_read(UC_ARM_REG_LR))
 hook=c.hook_add(UC_HOOK_CODE,game,begin=main,end=main+0x18ffffff)
 c.emu_start(base+0x12cc,base+0x12d0,count=12000)
 c.hook_del(hook)
 assert c.reg_read(UC_ARM_REG_PC)==base+0x12d0
 assert c.reg_read(UC_ARM_REG_SP)==sp and c.reg_read(UC_ARM_REG_R0)==1
 assert [c.reg_read(r) for r in saved]==[i+0x1100 for i in range(len(saved))]
 assert u(c,mem)==0xabcdef00+int(opened),(queries,available,opened)
 return queries
assert check(set(),False)==native()
assert check({11160,11150,11106,11253},False)==native()
for qid in (11162,11163):
 assert check(set(),False,qid)==native()
 for j,q in enumerate(native()):assert check({q},True,qid)==native()[:j+1]
print("PASS G2 unlock with any of 43 standard G2 quests.")
for q,rank in ((11163,12),(11162,12),(11161,14),(11160,14),(11253,13),(11252,13),(11251,14)):
 w(c,fr,q//100);w(c,fr+16,q%100);w(c,fr+8,0);c.reg_write(UC_ARM_REG_R0,fr)
 stop(c,base+0x1878,[base+0x187c])
 assert q//100-u(c,fr+8)==rank
print("PASS rank award handling and preceding quests.")
def bind_test(n):
    c=init(d)
    # GU board loop takes a byte, hides the hyper badge and returns index + 1.
    w(c,fr+4,251)
    call(c,0x7c34,until=0x7c38)
    assert u(c,fr+4)==0
    assert call(c,0x7bec,until=0x7bf0)==1 and u(c,fr)==248
    assert call(c,0x7bec,until=0x7bf0)==0 # no stale byte
    ui,objs,array,obj,sprites,spr,ids,gui,entry,tex,atlas=[mem+0x10000+0x1000*j for j in range(11)]
    # Use a live texture handle in DE's cache, with a mocked GUI lookup.
    for p,v in [(ui+0x24,objs),(objs+0x298,1),(objs+0xf8,array),(array,obj),(obj+0xd8,sprites),(sprites,spr),
                (spr+0x78,gui),(entry+0x28,tex),(tex+0xdc,n),(tex+0xe0,n),(atlas+0xdc,n),(atlas+0xe0,n),
                (atlas+0xd0,1),(base+0x1e2c5c+4*(n//512-1),atlas)]:
        w(c,p,v)
    c.mem_write(base+0x1e2c55+n//512-1,b'\1')
    c.mem_write(main+0xb80fd0,asm(0,f'movw r0,#{entry&65535};movt r0,#{entry>>16};bx lr'))
    for q,pair,icon,result in [(11163,(2,7),6,232),(0,(24,25),247,232),(11162,(2,7),6,237),(11162,(24,25),246,237),(11208,(2,7),6,6),(0,(24,25),237,233),(11161,(2,7),219,197),(11161,(24,25),245,197),(0,(24,25),197,196),(11160,(2,7),219,216),(11150,(2,7),219,219),(11160,(24,25),216,216),(0,(24,25),242,242),(0,(24,25),122,122),(11253,(2,7),122,242),
                               (11319,(2,7),122,122),(1011037,(2,7),122,122),(11253,(2,7),242,242),
                               (11253,(24,25),122,122),(11252,(2,7),125,241),(0,(2,7),122,122)]:
        quest(c,q)
        c.mem_write(fr,struct.pack('<4I',ui,0,0,icon))
        w(c,fr+28,main+(0x657048 if pair==(2,7) else 0x613290))
        w(c,fr+0x48,ids);c.mem_write(ids,struct.pack('<2I',*pair))
        call(c,0x7ba4,until=0x7ba8)
        assert u(c,fr+12)==result,(q,icon,u(c,fr+12),result)
        custom=result>=196
        if custom:
            assert u(c,spr+0x100)==0x4d480000 and u(c,u(c,spr+0x104)+0x28)==atlas
        # Rebinding a native page immediately after the setter should succeed
        # for a regular monster and leave the custom atlas on an Ashen sprite.
        for idx in (*pair,77):
            w(c,fr+16,spr);w(c,fr+4,idx)
            assert call(c,0x1c67c)==int(custom and idx in pair)

    for q,expected in [(11163,232),(11160,216),(11161,197),(11162,237)]:
        for caller,scene,live,last in [(0x384848,0,q,0),(0x3c0150,0,0,q),(0x432b04,q,0,11150),(0x562000,q,0,0),(0x55ff84,q,0,0)]:
            quest(c,live)
            w(c,base+0x2504e0,scene);w(c,base+0x2504e4,last)
            for incoming in (47,109,219):
                c.mem_write(fr,struct.pack('<4I',ui,0,0,incoming))
                w(c,fr+28,main+caller);w(c,fr+0x48,ids);c.mem_write(ids,struct.pack('<2I',2,7))
                call(c,0x7ba4,until=0x7ba8)
                assert u(c,fr+12)==expected,(hex(caller),q,incoming,u(c,fr+12))
                assert u(c,spr+0x100)==0x4d480000 and u(c,u(c,spr+0x104)+0x28)==atlas
    for caller,live,last in [(0x384848,11150,11160),(0x613290,0,11161),(0x657048,0,11160),(0x384848,11151,11161)]:
        quest(c,live);w(c,base+0x2504e0,0);w(c,base+0x2504e4,last)
        c.mem_write(fr,struct.pack('<4I',ui,0,0,47));w(c,fr+28,main+caller)
        call(c,0x7ba4,until=0x7ba8)
        assert u(c,fr+12)==47,(hex(caller),live,last,u(c,fr+12))
    print('PASS',n,'px atlas, results fallback binding for Gigginox and both Jhens with live, latched and temporary quest IDs. Control menus and day quests pass.')
bind_test(512)
bind_test(1024)


import struct
from pathlib import Path

# Offset of the compiled V2 store and its memory extent within sUserInfo.
CH=mem+0x20000
STORE=CH+0x3900
END=mem+0x9500
# Real wrappers reached from the supplied V2 IPS.
HOOKS=[0x950,0x998,0x9e0,0xa28,0xab8,0xb00,0xb48,0xb90]
TOTAL,HUNTS,CAPTURES,SIZE,ADD,TRAP,MAXSIZE,MINSIZE=range(8)
def session(previous=None,ns=d):
    c=init(ns)
    # Load the same internal data pointers as NSO dynamic relocation.
    dyn=base+12+u(c,base+16)
    tags=dict(struct.iter_unpack('<II',c.mem_read(dyn,88)))
    for p,k in struct.iter_unpack('<II',c.mem_read(base+tags[17],tags[18])):
        assert k==23
        if base+p==base+0x1bd454:continue
        w(c,base+p,base+u(c,base+p))
    w(c,base+0x1b1000,main)
    w(c,main+0x1897f78,CH)
    c.mem_write(CH,previous or (b'K'*0x3900+bytes(0xaf8)+b'L'*0x300))
    return c
def snapshot(c):
    assert bytes(c.mem_read(CH,0x3900))==b'K'*0x3900
    assert bytes(c.mem_read(STORE+0xaf8,0x300))==b'L'*0x300
    return bytes(c.mem_read(CH,0x3900+0xaf8+0x300))
def dispatch(c,kind,em,value=0):
    c.reg_write(UC_ARM_REG_R0,CH)
    c.reg_write(UC_ARM_REG_R1,em)
    c.reg_write(UC_ARM_REG_R2,value)
    c.reg_write(UC_ARM_REG_LR,END)
    c.reg_write(UC_ARM_REG_SP,sp)
    pc=base+HOOKS[kind]
    # Stop if the V2 handler hands the request back to the native game.
    # Otherwise the real V2 epilogue returns directly to the caller.
    exits=[]
    def at_native(cpu,ad,size,extra):
        exits.append(ad);cpu.emu_stop()
    hook=c.hook_add(UC_HOOK_CODE,at_native,begin=pc+32,end=pc+32)
    try:
        c.emu_start(pc,END,count=250000)
    except Exception:
        print('save test failed at',hex(c.reg_read(UC_ARM_REG_PC)-base),kind,em)
        raise
    finally:
        c.hook_del(hook)
    assert c.reg_read(UC_ARM_REG_SP)==sp
    assert c.reg_read(UC_ARM_REG_PC)==(pc+32 if exits else END)
    assert c.reg_read(UC_ARM_REG_R1)==em
    if exits:
        assert c.reg_read(UC_ARM_REG_R0)==CH
        return None
    return c.reg_read(UC_ARM_REG_R0)
def row(c,em):
    n=struct.unpack('<H',c.mem_read(STORE+6,2))[0]
    assert n<=232
    entries=list(struct.iter_unpack('<6H',c.mem_read(STORE+16,n*12))) if n else []
    assert len(entries)==len({r[0] for r in entries})
    return next((r for r in entries if r[0]==em),None)
ch=mem+0x30000
def character(ns=d):
 c=machine(ns)
 w(c,main+0x1897f78,ch)
 c.mem_write(ch,bytes(0x5000))
 return c
def obtained(c,mode,item):
 c.reg_write(UC_ARM_REG_R0,mem+0x50000)
 c.reg_write(UC_ARM_REG_R1,item)
 c.reg_write(UC_ARM_REG_LR,mem+0x71000)
 pc=base+0xaca8+32*mode
 c.emu_start(pc,mem+0x71000,count=1024)
 assert c.reg_read(UC_ARM_REG_PC)==mem+0x71000 and c.reg_read(UC_ARM_REG_SP)==sp
 return c.reg_read(UC_ARM_REG_R0)
c=character()
def listed(cat,bit):
 c.reg_write(UC_ARM_REG_R0,ch)
 c.reg_write(UC_ARM_REG_R1,cat);c.reg_write(UC_ARM_REG_R2,bit)
 c.reg_write(UC_ARM_REG_LR,mem+0x71000)
 c.emu_start(base+0x7880,mem+0x71000,count=100)
 assert c.reg_read(UC_ARM_REG_PC)==mem+0x71000 and c.reg_read(UC_ARM_REG_SP)==sp
 return c.reg_read(UC_ARM_REG_R0)
for cat,bit in enumerate(struct.unpack('<22I',d[0x1799c8:0x1799c8+88])):
 if bit:
  assert listed(cat,bit)==1
  if cat<=5:assert listed(cat,bit+1)==1
  if cat<=5 or cat in (13,14,18,19):
   assert listed(cat,bit+4)==1,(cat,bit)
   if cat<=5:assert listed(cat,bit+5)==1
for i in range(3304,3316):
 assert obtained(c,2,i)==0
 obtained(c,0,i)
 assert obtained(c,2,i)==1
print('PASS armor, weapon listings and all five new item history bits.')
c=session()
quest(c,11162)
assert dispatch(c,ADD,3,1)is not None
assert dispatch(c,HUNTS,0xc03)==1
assert dispatch(c,HUNTS,3)is None
assert dispatch(c,TRAP,3,1)is not None
assert dispatch(c,CAPTURES,0xc03)==1
assert dispatch(c,MAXSIZE,3,111)is not None
c=session(snapshot(c))
quest(c,11208)
assert dispatch(c,ADD,3,1)is None and dispatch(c,HUNTS,0xc03)==1
print('PASS hunting and capture tallies persist separately from Khezu.')
c=init(d)
stop(c,base+0x17fa00,[base+0x17fa4c])
assert u(c,base+0x251000+168*4)==168
assert struct.unpack('<IHBBHHBBBB',c.mem_read(base+0x250500+168*16,16))==(300,0xc03,11,5,266,65535,3,1,1,0)
w(c,fr+24,168);assert call(c,0x17fbb0)==1 and u(c,fr)==1
w(c,fr+4,0xc03);assert call(c,0x17fc00)==1 and u(c,fr)==300
for site in (0x55ff00,0x56dd00,0x613290,0x5b0bd4,0x5b21cc,0x5b2298,0x5b230c):
 assert call(c,0x17fcac,ret=main+site,r1=0xc03)==246
print("PASS Monster List ID 168, name, visibility, Notes portrait.")
for active,posted,target in [(11162,11163,True),(11162,0,True),(0,11162,True),(11162,11208,False),(11208,0,False),(11160,0,False),(11161,0,False)]:
 c=machine();quest(c,active,posted)
 w(c,fr+4,3);call(c,0x28c,until=0x290 if target else 0xe0d8)
 assert u(c,fr+4)==(0xc03 if target else 3)
 if target:
  assert call(c,0x17fcac,ret=main+0x657044,r1=3)==246
  assert call(c,0x17fcac,ret=main+0x384848,r1=3)==246
  assert call(c,0x10b18,r0=11162)==call(c,0x10b18,r0=11159)!=0
  assert call(c,0x10908,r0=11162,r1=mem)==41 and u(c,mem)==2
  w(c,fr+4,3);w(c,fr,mem+0x32000);w(c,mem+0x32000+164,mem+0x34000);w(c,mem+0x34000+44,4)
  assert call(c,0x180820)==1 and u(c,fr)==base+0x17bde0
print('PASS solo and posted quest actor, reward override, target camera, results, Tundra owner and ordinary Khezu.')
c=session()
quest(c,11163)
assert dispatch(c,ADD,3,1)is not None
assert dispatch(c,HUNTS,0xd03)==1
assert dispatch(c,HUNTS,3)is None
assert dispatch(c,TRAP,3,1)is not None
assert dispatch(c,CAPTURES,0xd03)==1
assert dispatch(c,MAXSIZE,3,111)is not None
c=session(snapshot(c))
quest(c,11208)
assert dispatch(c,ADD,3,1)is None and dispatch(c,HUNTS,0xd03)==1
print('PASS hunting and capture tallies persist separately from Khezu.')
c=init(d)
stop(c,base+0x17fa00,[base+0x17fa4c])
assert u(c,base+0x251000+169*4)==169
assert struct.unpack('<IHBBHHBBBB',c.mem_read(base+0x250500+169*16,16))==(302,0xd03,11,5,267,65535,3,1,1,0)
w(c,fr+24,169);assert call(c,0x17fbb0)==1 and u(c,fr)==1
w(c,fr+4,0xd03);assert call(c,0x17fc00)==1 and u(c,fr)==302
for site in (0x55ff00,0x56dd00,0x613290,0x5b0bd4,0x5b21cc,0x5b2298,0x5b230c):
 assert call(c,0x17fcac,ret=main+site,r1=0xd03)==247
print("PASS Monster List ID 169, name, visibility, Notes portrait.")
for active,posted,target in [(11163,11162,True),(11163,0,True),(0,11163,True),(11163,11208,False),(11208,0,False),(11160,0,False),(11161,0,False)]:
 c=machine();quest(c,active,posted)
 w(c,fr+4,3);call(c,0x28c,until=0x290 if target else 0xe0d8)
 assert u(c,fr+4)==(0xd03 if target else 3)
 if target:
  assert call(c,0x17fcac,ret=main+0x657044,r1=3)==247
  assert call(c,0x17fcac,ret=main+0x384848,r1=3)==247
  assert call(c,0x10b18,r0=11163)==call(c,0x10b18,r0=11159)!=0
  assert call(c,0x10908,r0=11163,r1=mem)==41 and u(c,mem)==2
  w(c,fr+4,3);w(c,fr,mem+0x32000);w(c,mem+0x32000+164,mem+0x34000);w(c,mem+0x34000+44,4)
  assert call(c,0x180820)==1 and u(c,fr)==base+0x173000
print('PASS solo and posted quest actor, reward override, target camera, results, Tundra owner and ordinary Khezu.')

c=session()
for qid,n in [(11162,2),(11163,3)]:
 quest(c,qid,22325-qid)
 for _ in range(n):assert dispatch(c,ADD,3,1)!=None
c=session(snapshot(c))
quest(c,11208)
assert dispatch(c,HUNTS,0xc03)==2 and dispatch(c,HUNTS,0xd03)==3
print('PASS reload of distinct Gigginox and Baleful totals, 2 and 3.')
