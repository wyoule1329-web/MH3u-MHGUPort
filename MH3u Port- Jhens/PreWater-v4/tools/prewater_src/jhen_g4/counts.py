from siegecheck import *
alias=0xc0c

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
c=session()
before=snapshot(c)
assert alias==0x0c0c
assert dispatch(c,HUNTS,alias)==dispatch(c,TOTAL,alias)==0
assert snapshot(c)==before
for q in (0,11319,1011037,648,11252):
    quest(c,q)
    for kind in [TOTAL,HUNTS,CAPTURES,ADD,MAXSIZE,MINSIZE]:
        assert dispatch(c,kind,12,1) is None,(q,kind)
    assert snapshot(c)==before
# No kill event, no increment. An amount of zero also leaves it alone.
quest(c,11253)
assert dispatch(c,ADD,12,0) is not None
assert snapshot(c)==before
assert dispatch(c,ADD,12,1) is not None
assert row(c,alias)==(alias,1,0,0,0,0)
assert dispatch(c,HUNTS,alias)==1 and dispatch(c,HUNTS,12) is None
print('PASS first Ashen kill creates a private V2 row. No kill event or a zero increment adds nothing. Regular, event and other Lao calls retain native handling.')
# Raw store records are read back in brand-new instances of the module.
c=session(snapshot(c))
assert dispatch(c,HUNTS,alias)==1
quest(c,0,11253)
assert dispatch(c,ADD,12,1) is not None
assert dispatch(c,MAXSIZE,12,2410)==1
assert dispatch(c,MINSIZE,12,2410)==1
assert dispatch(c,HUNTS,alias)==dispatch(c,TOTAL,alias)==2
assert dispatch(c,CAPTURES,alias)==0
assert dispatch(c,SIZE,alias,0)==dispatch(c,SIZE,alias,1)==2410
assert row(c,alias)==(alias,2,0,2410,2410,0)
saved=snapshot(c)
for q,posted in [(11319,0),(1011037,0),(11253,11319),(11253,1011037)]:
    quest(c,q,posted)
    assert dispatch(c,ADD,12,1) is None
    assert dispatch(c,HUNTS,12) is None
    assert dispatch(c,HUNTS,alias)==2 and snapshot(c)==saved
print('PASS two separate Ashen increments across sessions, posted quest priority, both size records and unchanged native Lao handling.')
# Existing V2 variant entries and the previous combined count.
# GU owns regular Lao kills. Model a preexisting total of 17 only when
# V2 explicitly returns control to GU. Confirm only the native branch
# changes that simulated value.
c=session()
for q,em,key in [(11252,42,0xc2a),(11251,55,0xc37)]:
    quest(c,q)
    assert dispatch(c,ADD,em,4) is not None
    assert dispatch(c,HUNTS,key)==4
others=bytes(c.mem_read(STORE+16,24))
native=17
for q,expected in [(11253,(17,1)),(11319,(18,1)),(11253,(18,2)),(1011037,(19,2)),(11253,(19,3))]:
    quest(c,q)
    if dispatch(c,ADD,12,1) is None:native+=1
    c=session(snapshot(c))
    assert (native,dispatch(c,HUNTS,alias))==expected
    assert bytes(c.mem_read(STORE+16,24))==others
    assert dispatch(c,HUNTS,12) is None
    assert dispatch(c,HUNTS,0xc2a)==dispatch(c,HUNTS,0xc37)==4
assert dispatch(c,TOTAL,alias)==3
print('PASS interleaved hunts with a simulated prior Lao total of 17. After 2 regular/event and 3 Ashen tallies, native 19 and Ashen 3. No change to Sand Barioth or Rust Duramboros.')
# Existing V2 cap, character isolation, unavailable save and unknown store.
other=session()
assert dispatch(other,HUNTS,alias)==0
quest(other,11253)
assert dispatch(other,ADD,12,9999) is not None
assert dispatch(other,ADD,12,1) is not None
assert dispatch(other,HUNTS,alias)==9999
assert dispatch(c,HUNTS,alias)==3
other=session()
other.mem_write(STORE,b'OtherStore')
prior=snapshot(other)
quest(other,11253)
assert dispatch(other,ADD,12,1) is not None
assert snapshot(other)==prior
w(other,main+0x1897f78,0)
assert dispatch(other,ADD,12,1) is not None
assert snapshot(other)==prior
print('PASS separate characters and 9999 cap. Missing and foreign stores left undisturbed.')

def notes(ns):
    c=init(ns)
    lst=base+0x250500
    order=base+0x251000
    c.mem_write(lst+156*16,b'Z'*208)
    c.mem_write(order+156*4,b'Y'*48)
    stop(c,base+0x17fa00,[base+0x17fa4c])
    return c,bytes(c.mem_read(lst+156*16,208)),struct.unpack('<12I',c.mem_read(order+156*4,48))

c,rows,order=notes(d)
assert order[10]==166 and order[11]==167
assert struct.unpack_from('<IHBBHH',rows,160)==(298,0xc5c,13,7,264,65535)
assert struct.unpack_from('<IHBBHH',rows,176)==(299,0xd5c,13,7,265,65535)
assert rows[192:]==struct.pack('<4I',0,0xffffffff,0,0)
for index in range(156,168):
    w(c,fr+20,index)
    assert call(c,0x17fb60)==0 and u(c,fr)==0xffffffff
    w(c,fr+24,index)
    assert call(c,0x17fbb0)==1 and u(c,fr)==1
w(c,fr+24,168)
assert call(c,0x17fbb0)==1 and u(c,fr)==0
w(c,fr+4,0xc5c)
assert call(c,0x17fc00)==1 and u(c,fr)==298
w(c,fr+4,0xfeed0c5c)
call(c,0x17fe80,until=0x1deb0)
assert u(c,fr+4)==0xfeed005c
print('PASS Notes 166 and 167, title, visibility, size definition, sentinel.')
target=0xc5c
lessees=base+0x1b1cb0
def slot(c,i=0,owner=33):
 c.mem_write(lessees,bytes([255])*7)
 c.mem_write(lessees+i,bytes([owner]))
 return 0x1064+i
c=session()
assert dispatch(c,HUNTS,92)==dispatch(c,HUNTS,target)==0
for j in range(7):
 k=slot(c,j)
 quest(c,11150)
 assert dispatch(c,ADD,k,1)is not None
 assert dispatch(c,HUNTS,92)==j+1 and dispatch(c,HUNTS,target)==j,(j,row(c,92),row(c,target))
 quest(c,11160)
 assert dispatch(c,ADD,k,1)is not None
 assert dispatch(c,HUNTS,92)==j+1 and dispatch(c,HUNTS,target)==j+1,(j,row(c,92),row(c,target))
 c=session(snapshot(c))
print('PASS interleaved Dah’ren and Jhen slays in all seven leased slots, with reload after each pair.')
# Preserve previous combined total. A repel provides no successful kill event.
c=session()
quest(c,11150);k=slot(c)
dispatch(c,ADD,k,17)
assert row(c,92)[1]==17 and row(c,target)==None
old=snapshot(c)
quest(c,11160)
dispatch(c,ADD,k,0)
assert snapshot(c)==old
for active,posted,expected in [(11160,0,(17,1)),(11160,11150,(18,1)),(11151,11160,(18,2)),(11151,0,(19,2)),(0,11160,(19,3))]:
 c=session(snapshot(c));k=slot(c,5);quest(c,active,posted)
 dispatch(c,ADD,k,1)
 assert (dispatch(c,HUNTS,92),dispatch(c,HUNTS,target))==expected
 assert (dispatch(c,TOTAL,92),dispatch(c,TOTAL,target))==expected
 assert dispatch(c,CAPTURES,target)==0
assert row(c,target)[1]==3 and row(c,92)[1]==19
c=session(snapshot(c))
quest(c,11160);k=slot(c,4)
dispatch(c,MAXSIZE,k,100);dispatch(c,MINSIZE,k,100)
assert dispatch(c,SIZE,target,0)==dispatch(c,SIZE,target,1)==100
for owner in [40,12,30,34]:
 k=slot(c,1,owner)
 dispatch(c,ADD,k,1)
 assert row(c,target)[1]==3 and row(c,92)[1]==19
assert dispatch(c,HUNTS,target)==3
print('PASS preserved 17 old combined kills, then two Dah’ren and three Jhen kills give 19 and 3. Zero increment, different owners, direct size reads and quest priority passed.')
for q in [11150,11160,0]:
 c=session();quest(c,0,q)
 for site in (0x55ff00,0x5b0bd4,0x5b225c):
  w(c,fr+28,main+site);w(c,fr+4,92)
  call(c,0x17fc00,until=0xe624)
  assert u(c,fr+4)==92
  w(c,fr+4,target)
  assert call(c,0x17fc00)==1 and u(c,fr)==298
  assert call(c,0x17fcac,ret=main+site,r1=target)==216
print('PASS Hunter’s Notes keeps independent Jhen title and icon even with either quest posted. Dah’ren name uses the original lookup.')
target2=0xd5c
c=session()
for k in range(7):
 em=slot(c,k)
 for q,expected in [(11150,(k+1,k,k)),(11160,(k+1,k+1,k)),(11161,(k+1,k+1,k+1))]:
  quest(c,q)
  assert dispatch(c,ADD,em,1)is not None
  assert tuple(dispatch(c,HUNTS,t)for t in [92,target,target2])==expected,(q,expected,row(c,target2))
 c=session(snapshot(c))
for q in [11161,11150,11160,0]:
 quest(c,0,q)
 for site in (0x55ff00,0x5b0bd4,0x5b225c):
  w(c,fr+28,main+site);w(c,fr+4,target2)
  assert call(c,0x17fc00)==1 and u(c,fr)==299
  assert call(c,0x17fcac,ret=main+site,r1=target2)==245
print('PASS Dah’ren, regular and Hallowed Jhen in all seven leased slots. Three separate counters survive simulated reloads. Hallowed title and icon remain separate when switching postings.')
for q in (11160,11161):
 c=session();quest(c,q)
 k=slot(c,4)
 assert dispatch(c,ADD,k,1) is not None
 assert dispatch(c,MAXSIZE,k,111) is not None
 assert u(c,base+0x2504e4)==q,(q,u(c,base+0x2504e4))
 quest(c,0)
 for site in (0x384848,0x3c0120):
  w(c,fr+28,main+site);w(c,fr+4,k)
  assert call(c,0x17fc00)==1 and u(c,fr)==q-11160+298
  assert call(c,0x17fcac,ret=main+site,r1=k)==(216 if q==11160 else 245)
print('PASS quest ID latched by actual size handler, followed by Monster Log title and icon with no live or posted quest.')
