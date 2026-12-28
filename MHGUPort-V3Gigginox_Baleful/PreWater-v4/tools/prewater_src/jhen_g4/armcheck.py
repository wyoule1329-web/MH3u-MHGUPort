"""Exercise the add-on in a synthetic ARM environment, with no game running."""
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
from runtime import *
from catalog import U
base=0x100000;main=0x600000; mem=0x400000;fr=mem+0x2000;sp=mem+0x8000
def cpu(d):
 c=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 c.mem_map(base,0x300000);c.mem_map(mem,0x100000);c.mem_map(main,0x1900000)
 for i in range(3):
  off,va,sz=struct.unpack_from('<3I',d,16+i*16);seg=d[off:off+sz]
  assert sha256(seg).digest()==d[160+32*i:192+32*i]
  c.mem_write(base+va,seg)
 c.reg_write(UC_ARM_REG_SP,sp);c.reg_write(UC_ARM_REG_R0,fr)
 return c
def u(c,a):return U(c.mem_read(a,4))
def w(c,a,v):c.mem_write(a,struct.pack('<I',v))
def stop(c,entry,exits):
 seen=[]
 def watch(cpu,addr,sz,extra):
  if addr in exits:
   seen.append(addr);cpu.emu_stop()
 hook=c.hook_add(UC_HOOK_CODE,watch)
 c.emu_start(entry,0,count=60000)
 c.hook_del(hook)
 assert seen,hex(c.reg_read(UC_ARM_REG_PC))
 return seen[-1]
def extra(d):
 c=cpu(d)
 for r,val in [(UC_ARM_REG_R8,mem),(UC_ARM_REG_R5,232),(UC_ARM_REG_R4,fr+0x1000),(UC_ARM_REG_FP,fr+0x3000)]:c.reg_write(r,val)
 w(c,sp+16,0x1234)
 stop(c,base+0x15237c,[base+0x152380])
 assert c.reg_read(UC_ARM_REG_R0)==0x1234
 n=c.reg_read(UC_ARM_REG_R5)
 return [(u(c,mem+j*4),c.mem_read(fr+4096+j,1)[0],c.mem_read(fr+0x3000-0x4f8+j,1)[0]) for j in range(232,n)]
QID=11160
d=Path('Patch/exefs/subsdk1').read_bytes()
old=extra(Path('base/subsdk1').read_bytes());new=extra(d)
assert new==old+[(QID,0,1),(11161,0,1)] and len(old)==38
print('PASS V2 extra list preserves all 38 entries, adds two regular quests at the end.')
c=cpu(d)
# Model the original module loader's global data pointers.
w(c,base+0x1bd454,base+0x1b1000);w(c,base+0x1b1000,main)
a=main+0x188ad90;w(c,a,mem+0xa000);w(c,a+0xa8,mem+0xc000)
for q in (11369,11290,11405,11319,11343,11304,11252):
 w(c,fr+8,q);w(c,fr+4,mem);c.reg_write(UC_ARM_REG_R0,fr)
 assert stop(c,base+0x12cc,[base+0x17a100,main+0x3b2174])==base+0x17a100
print('PASS unrelated quests still use the V2 handler.')
from hooks import gate
def native():return list(struct.unpack("<74H",gate())[:-1])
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
for qid in (11160,11161):
 assert check(set(),False,qid)==native()
 for j,q in enumerate(native()):assert check({q},True,qid)==native()[:j+1]
print("PASS G4 unlock with any of the 73 standard G4 quests.")
for q,rank in ((11161,14),(11160,14),(11253,13),(11252,13),(11251,14)):
 w(c,fr,q//100);w(c,fr+16,q%100);w(c,fr+8,0);c.reg_write(UC_ARM_REG_R0,fr)
 stop(c,base+0x1878,[base+0x187c])
 assert q//100-u(c,fr+8)==rank
print("PASS G4 award handling and preceding quests.")
def init(ns):
    c=cpu(ns)
    c.reg_write(UC_ARM_REG_C1_C0_2,0xf00000)
    c.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    w(c,base+0x1bd454,base+0x1b1000)
    w(c,base+0x1b1000,main)
    w(c,main+0x188ad90,mem+0xa000)
    w(c,main+0x188ae38,mem+0xb000)
    c.mem_write(base+0xec2c,asm(0,'bx lr'))
    return c
def quest(c,q,posted=0):
    w(c,mem+0xa000+0xe0,q)
    w(c,mem+0xb000+0xd68,posted)
def call(c,addr,ret=mem+0x4500,r1=0,r0=fr,until=None):
    c.reg_write(UC_ARM_REG_R0,r0)
    c.reg_write(UC_ARM_REG_R1,r1)
    c.reg_write(UC_ARM_REG_LR,ret)
    stop(c,base+addr,[ret if until is None else base+until])
    assert c.reg_read(UC_ARM_REG_SP)==sp
    return c.reg_read(UC_ARM_REG_R0)
from mod import gs,vs
quests=[int(k[-11:-4]) for k in list(gs)+list(vs) if 'questData_' in k and k.endswith('.ext')]
c=init(d)
for q in quests:
 w(c,fr+8,q);c.reg_write(UC_ARM_REG_R0,fr)
 c.emu_start(base+0x12cc,base+0x183280,count=11)
 assert c.reg_read(UC_ARM_REG_PC)==base+0x183280
 quest(c,q);w(c,fr+4,92);c.reg_write(UC_ARM_REG_R0,fr)
 c.emu_start(base+0x28c,base+0x183e50,count=100)
 assert c.reg_read(UC_ARM_REG_PC)==base+0x183e50 and u(c,fr+4)==92
print("PASS all",len(quests),"existing quest IDs retain prior availability and archive routing.")
from loot import record
for q,posted,id_,rank,expected in [
 (11160,0,12,4,True),(11160,0,92,4,True),(0,11160,92,4,True),(11160,0,0xc5c,4,True),
 (11160,11319,92,4,False),(11319,0,92,4,False),(11160,0,42,4,False),
 (11160,0,92,3,False),(0,0,92,4,False),(11252,0,42,4,False),(11251,0,55,4,False)]:
 c=init(d);quest(c,q,posted)
 w(c,fr,mem);w(c,fr+4,id_);w(c,mem+0xa4,mem+0x500);w(c,mem+0x500+44,rank)
 if expected:
  assert call(c,0x180820)==1 and u(c,fr)==base+0x17ad00
  assert c.mem_read(u(c,fr),468)==record()
 else:
  assert call(c,0x180820,until=0x182200)==fr and u(c,fr)==mem
print('PASS 11 result dispatch cases including quest 11160, posted quests, rank, other monsters, Rust and Sand fallthrough.')

def bind_test(n):
    c=init(d)
    # GU board loop takes a byte, hides the hyper badge and returns index + 1.
    w(c,fr+4,220)
    call(c,0x7c34,until=0x7c38)
    assert u(c,fr+4)==0
    assert call(c,0x7bec,until=0x7bf0)==1 and u(c,fr)==217
    assert call(c,0x7bec,until=0x7bf0)==0 # no stale byte
    ui,objs,array,obj,sprites,spr,ids,gui,entry,tex,atlas=[mem+0x10000+0x1000*j for j in range(11)]
    # Use a live texture handle in DE's cache, with a mocked GUI lookup.
    for p,v in [(ui+0x24,objs),(objs+0x298,1),(objs+0xf8,array),(array,obj),(obj+0xd8,sprites),(sprites,spr),
                (spr+0x78,gui),(entry+0x28,tex),(tex+0xdc,n),(tex+0xe0,n),(atlas+0xdc,n),(atlas+0xe0,n),
                (atlas+0xd0,1),(base+0x1e2c5c+4*(n//512-1),atlas)]:
        w(c,p,v)
    c.mem_write(base+0x1e2c55+n//512-1,b'\1')
    c.mem_write(main+0xb80fd0,asm(0,f'movw r0,#{entry&65535};movt r0,#{entry>>16};bx lr'))
    for q,pair,icon,result in [(11161,(2,7),219,197),(11161,(24,25),245,197),(0,(24,25),197,196),(11160,(2,7),219,216),(11150,(2,7),219,219),(11160,(24,25),216,216),(0,(24,25),242,242),(0,(24,25),122,122),(11253,(2,7),122,242),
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

    for q,expected in [(11160,216),(11161,197)]:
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
    print('PASS',n,'px atlas, results fallback binding for Jhen and Hallowed with live, latched and temporary quest IDs. Control menus and day quests pass.')
bind_test(512)
bind_test(1024)
