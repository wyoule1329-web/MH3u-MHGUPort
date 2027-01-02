"""Synthetic save selection, loader, packer and writer regression. No actual player files.
The FS shim follows the PreWater project tools/test_savefile.py. This runs
the released subsdk1, including the actual ARM merge and split routines.
"""
from build9 import *
import struct
import modsave as M
from unicorn import Uc,UcError,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_INTR
from unicorn import arm_const as A
FS = {0x13f04b4: 'open', 0x13f04a8: 'create', 0x13f043c: 'size', 0x13f0448: 'read', 0x13f0454: 'write',
      0x13f0460: 'flush', 0x13f046c: 'close', 0x13f0424: 'delete', 0x13f0db4: 'commit'}   # savefile.c's nn::fs imports
IMAGE_SIZE = 0x4EB898
IMG, MGR, ST, REGS = 0x30000000, 0x2F000000, 0x2F010000, 0x2F020000
SLOT_OFF = [0x1000 + k * 0x120000 for k in range(3)]
MAINB=0x40000000
STACK,RET,HEAP,EXT=0x28000000,0x29000000,0x2a000000,0x2b000000
def patchname(k,kind=''):
    return f'savedata:\\mhgu_de_{k+1}{kind}.bin'
def piece(k):return M.WORN_CACHE+44*k+4
def fixture(kind=11,weapon=163,armor=1398,expanded=False,key=0x3579,gen=7):
    s=bytearray(M.SLOT_SIZE)
    e=bytearray(M.EQ_BYTES)
    s[M.WORN:M.WORN+14]=b'\xff'*14
    for o in M.WEAPON_CLASS:s[o]=kind
    # Vanilla placeholder of a different class and a non-default appearance dye.
    s[M.EQBOX:M.EQBOX+36]=M.eq_entry(8,1)
    for i in range(6):
        eq=bytearray(M.eq_entry(7+kind if not i else i,weapon if not i else armor))
        eq[15:18]=bytes([0x33,0x7a,0x58])
        ix=(2005 if expanded else 5)+i
        struct.pack_into('<H',s,M.WORN+2*i,ix)
        s[piece(i):piece(i)+36]=eq
        buf,at=(e,(ix-2000)*36)if expanded else(s,M.EQBOX+ix*36)
        buf[at:at+36]=eq
    live=bytes(s)
    pair=M.eq_split(s,e,key,3) if expanded else None
    side,left=M.split(s,[],key,gen)
    assert side and not left
    # A real slot is linked when the player is loaded.
    loaded=bytearray(live)
    loaded[M.RESERVED:M.RESERVED+16]=s[M.RESERVED:M.RESERVED+16]
    return (bytes(s),side,pair,bytes(loaded))

def files(fixtures):
    img=bytearray(IMAGE_SIZE)
    disk={}
    for k,off in enumerate(SLOT_OFF):
        struct.pack_into('<I',img,16+4*k,off)
        if k>=len(fixtures) or not fixtures[k]:continue
        slot,side,pr,_=fixtures[k]
        img[off:off+M.SLOT_SIZE]=slot
        img[4+k]=1
        if side:disk[patchname(k)]=bytearray(side.ljust(M.FILE_SIZE,b'\0'))
        if pr:disk[patchname(k,'_eq1')]=bytearray(pr.ljust(M.EQ_FILE_SIZE,b'\0'))
    return bytes(img),disk

class Game:
    def __init__(self,module,img,disk,base=0x42715000,big=True):
        self.log,self.ops,self.handles,self.tick=[],[],{},0
        self.disk={k:bytearray(v) for k,v in disk.items()}
        self.fail,self.readfail=set(),set()
        self.base=base
        uc=self.uc=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        uc.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        for i in range(3):
            off,a,n,bss=unpack_from('<4I',module,16+16*i)
            uc.mem_map(base+a,(n+bss+4095)&~4095)
            uc.mem_write(base+a,module[off:off+n])
        for p,n in [(STACK-0x100000,0x100000),(RET,4096),(IMG,0x4ec000),
                    (MGR,0x40000),(HEAP,0x100000),(EXT,0x20000),(MAINB+0x13f0000,4096)]:
            uc.mem_map(p,n)
        def w(p,v):uc.mem_write(p,pack('<I',v))
        for a in FS:w(MAINB+a,0xe12fff1e)
        uc.reg_write(A.UC_ARM_REG_C1_C0_2,0xf00000)
        uc.reg_write(A.UC_ARM_REG_FPEXC,0x40000000)
        uc.hook_add(UC_HOOK_INTR,self.on_svc)
        uc.hook_add(UC_HOOK_CODE,self.on_fs,begin=MAINB+0x13f0000,end=MAINB+0x13f0fff)
        w(base+0x1bd454,base+0x1b1000)
        w(base+0x1b1000,MAINB)
        # Mock the four live box access/log callbacks and the heap allocator.
        for a in [0x3ecb0,0x3ffc8,0x3fe6c]:w(base+a,0xe12fff1e)
        for a,addr in [(0x3f9b4,HEAP if big else 0),(0x3eae0,EXT)]:
            uc.mem_write(base+a,pack('<III',0xe59f0000,0xe12fff1e,addr))
        self.syms={}
        for name,pos in [('read',0xfd0),('parse',0xcd0),('parsed',0xd18),('pack',0xc88),('write',0xf88)]:
            op=unpack_from('<I',module,256+pos)[0]
            assert op>>24==0xeb
            self.syms[name]=base+pos+8+4*(op&0xffffff)
        self.syms['merge_restored']=base+0x23278
        self.seen={}
        def snapshot(uc,a,n,data):
            self.seen[a-base]=self.image()
        for before,_ in CALLS.values():
            if before!=0x29e30:
                uc.hook_add(UC_HOOK_CODE,snapshot,begin=base+before,end=base+before)
        uc.mem_write(IMG,img)
        self.mgr('system')
    def image(self):return bytes(self.uc.mem_read(IMG,IMAGE_SIZE))
    def slot(self,k):return bytes(self.uc.mem_read(IMG+SLOT_OFF[k],M.SLOT_SIZE))

    def on_svc(self, uc, intno, _):
        imm = struct.unpack('<I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_PC) - 4, 4))[0] & 0xFFFFFF
        if imm == 0x27:                                                   # logf
            p, n = uc.reg_read(A.UC_ARM_REG_R0), uc.reg_read(A.UC_ARM_REG_R1)
            self.log.append(bytes(uc.mem_read(p, n)).decode('utf-8', 'replace'))
        elif imm == 0x1E:                                                 # systick
            self.tick += 1000
            uc.reg_write(A.UC_ARM_REG_R0, self.tick); uc.reg_write(A.UC_ARM_REG_R1, 0)
        else:
            raise RuntimeError('svc %#x' % imm)

    def cstr(self, p):
        b = bytes(self.uc.mem_read(p, 64))
        return b[:b.index(0)].decode()

    def on_fs(self, uc, addr, size, _):
        r = [uc.reg_read(x) for x in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)]
        stk = struct.unpack('<2I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_SP), 8))
        op, ret, off = FS[addr - MAINB], 0, r[2] | r[3] << 32
        if op == 'open':
            p = self.cstr(r[1])
            self.ops.append(('open', p))
            if p not in self.disk: ret = 0x202
            else:
                self.handles[len(self.handles) + 1] = p
                uc.mem_write(r[0], struct.pack('<I', len(self.handles)))
        elif op == 'create':
            p = self.cstr(r[0])
            if p in self.fail: ret = 1
            else: self.disk[p] = bytearray(off)
        elif op == 'size':
            uc.mem_write(r[0], struct.pack('<q', len(self.disk[self.handles[r[1]]])))
        elif op == 'read' and self.handles[r[1]] in self.readfail:
            ret = 0x2EE
        elif op == 'read':
            d = self.disk[self.handles[r[1]]][off:off + stk[1]]
            uc.mem_write(stk[0], bytes(d)); uc.mem_write(r[0], struct.pack('<I', len(d)))
        elif op == 'write':
            p = self.handles[r[0]]
            self.ops.append(('write', p))
            if p in self.fail: ret = 0x1234
            else: self.disk[p][off:off + stk[1]] = bytes(uc.mem_read(stk[0], stk[1]))
        elif op == 'delete':
            self.disk.pop(self.cstr(r[0]), None)
        elif op == 'commit':
            self.ops.append(('commit', self.cstr(r[0])))
        uc.reg_write(A.UC_ARM_REG_R0, ret)

    def call(self, name, *args):
        for i, a in enumerate(args): self.uc.reg_write(A.UC_ARM_REG_R0 + i, a)
        self.uc.reg_write(A.UC_ARM_REG_SP, STACK - 0x100)
        self.uc.reg_write(A.UC_ARM_REG_LR, RET)
        self.uc.emu_start(self.syms[name], RET, count=2_000_000_000)
        return self.uc.reg_read(A.UC_ARM_REG_R0)

    def hook(self, name, R1=0, R4=0):
        self.uc.mem_write(REGS, struct.pack('<8I', 0, R1, 0, 0, R4, 0, 0, 0))
        return self.call(name, REGS)

    def mgr(self, name):
        for o, v in ((0xCC4, 1), (0x4C, 0xC), (0x48, IMAGE_SIZE), (0x44, IMG), (0x24, 0)):
            self.uc.mem_write(MGR + o, struct.pack('<I', v))
        self.uc.mem_write(MGR + 0xE98, name.encode() + b'\0')
    def stream(self,which,k):
        self.uc.mem_write(ST,pack('<4I',0,0,IMG+SLOT_OFF[k],IMG))
        self.hook(which,R1=ST)
    def boot(self,name='system'):
        self.mgr(name)
        self.hook('read',R4=MGR)
        return self

def expected(fixtures):
    data=bytearray(files(fixtures)[0])
    for i,fx in enumerate(fixtures):
        if not fx:continue
        a=SLOT_OFF[i]
        for j in range(6):
            at=piece(j)
            data[a+at:a+at+36]=fx[3][at:at+36]
        data[a+0x240]=fx[3][0x240]
    return bytes(data)

def checks(old,new):
    trials=[fixture(),fixture(0,140,1419,True,key=999),fixture(1,5,18,key=123)]
    im,disk=files(trials)
    visible=expected(trials)
    assert im!=visible
    for name,reloc in [('system',0x42715000),('system_backup',0x32000000)]:
        baseline=Game(old,im,disk,reloc).boot(name)
        current=Game(new,im,disk,reloc).boot(name)
        assert baseline.image()==im and current.image()==visible
        assert baseline.ops==current.ops and current.disk==baseline.disk==disk
        for k in [1,2,0]:
            a=SLOT_OFF[k]
            for g in [baseline,current]:
                g.stream('parse',k)
                assert g.seen[0x2a818][a:a+M.SLOT_SIZE]==trials[k][0]
                assert g.slot(k)==trials[k][3]
                g.hook('parsed')
                assert g.slot(k)==trials[k][0]
            assert baseline.log==current.log
        assert baseline.image()==current.image()==im
        assert baseline.disk==current.disk==disk
        print('PASS ',name,'at',hex(reloc),'reproduced v8 fallback. v9 shows Glacial blades, Lambent, expanded gear and ordinary gear in separate slots. Same exact character merges, restores and file operations.')
    # A system write before a character loads (including backup recovery).
    for name in ['system','system_backup']:
        g=Game(new,im,disk).boot()
        g.mgr(name)
        g.hook('write',R4=MGR)
        assert g.seen[0x28710]==g.image()==im and g.disk==disk
    print('PASS  All three original headers restored ahead of unmarked system and backup writes.')
    # A pack followed by two writes. Include a different active item and
    # a fresh split, plus another occupied slot never passed to game_parse.
    for sel in [0,2]:
        for changed in [False,True]:
            sims=[]
            for runtime in [old,new]:
                g=Game(runtime,im,disk).boot()
                g.stream('parse',sel)
                g.hook('parsed')
                g.stream('pack',sel)
                active=bytearray(trials[sel][3])
                if changed:
                    # Change one visible piece on the active character.
                    for p in (piece(1),M.EQBOX+6*36):
                        struct.pack_into('<H',active,p+2,1399)
                g.uc.mem_write(IMG+SLOT_OFF[sel],bytes(active))
                g.hook('write',R4=MGR)
                g.mgr('system_backup')
                g.hook('write',R4=MGR)
                sims.append(g)
            a,b=sims
            assert a.image()==b.image() and a.ops==b.ops and a.disk==b.disk
            assert b.slot(1)==trials[1][0]
            again=Game(new,b.image(),b.disk).boot()
            assert again.slot(sel)[piece(1):piece(1)+36]==active[piece(1):piece(1)+36]
            assert again.slot(1)[piece(0):piece(0)+36]==trials[1][3][piece(0):piece(0)+36]
    print('PASS  Save, backup and restart after changing armor or leaving gear unchanged. Entire output images, mod files and file operations match v8 byte for byte.')
    g=Game(new,im,disk).boot()
    g.stream('pack',0)
    assert g.slot(0)==trials[0][0]
    assert g.seen[0x281a0][SLOT_OFF[0]:SLOT_OFF[0]+M.SLOT_SIZE]==trials[0][0]
    print('PASS  Direct packing before character load restores the original preview first.')
    # Refuse unrelated saves, unused slots, bad cache files, and wrong links.
    for case in ['unlinked','bad','absent','wrong-link','empty','different-save','failed-read','prowler','future','replaced','full','malformed','older-file']:
        img,ds=files([trials[0]])
        img=bytearray(img)
        o=SLOT_OFF[0]
        key=patchname(0)
        if case=='unlinked':img[o+M.RESERVED:o+M.RESERVED+4]=bytes(4)
        if case=='bad':ds[key][35]^=1
        if case=='absent':del ds[key]
        if case=='wrong-link':img[o+M.RESERVED+4]^=4
        if case=='empty':img[4]=0
        if case=='prowler':img[o+0x240]=15
        if case=='future':img[o+M.RESERVED+8]=1
        if case=='full':img[o+M.RESERVED+12]=2
        if case=='malformed':ds[key]=ds[key][:46]
        if case=='older-file':img[o+M.RESERVED+8]=9
        if case=='replaced':
            for i in range(6):img[o+piece(i)+2]^=0x18
        g=Game(new,bytes(img),ds)
        if case=='failed-read':g.readfail={key}
        g.boot('unrelated' if case=='different-save' else 'system')
        if case=='older-file':
            assert g.slot(0)[piece(1):piece(1)+36]==trials[0][3][piece(1):piece(1)+36]
        else:assert g.image()==img,case
        assert g.disk==ds
    print('PASS  Missing, truncated, unreadable, damaged, unlinked, mismatched, newer, unused, full, Prowler and unrelated data left alone. Older matching files accepted after unchanged saves.')
    # Both upper/lower added ID boundaries in every hunter weapon class.
    low=[137,129,132,127,109,0,110,127,110,115,108,126,112,83,81]
    high=[191,195,186,182,159,0,155,187,155,174,161,172,149,111,100]
    for k in range(15):
        if k==5:continue
        combos=[fixture(k,low[k],1287,key=1),fixture(k,high[k],1419,key=2),fixture(k,high[k]+1,1420,key=3)]
        x,dd=files(combos)
        g=Game(new,x,dd,big=False).boot()
        assert g.slot(2)==combos[2][0],k
        for j in [0,1]:
            assert g.slot(j)[0x110:0x241]==combos[j][3][0x110:0x241],(k,j)
        g.hook('write',R4=MGR)
        assert g.image()==x
    print('PASS  All 14 weapon classes, armor IDs at both ends of the mod range, and out-of-range controls. Normal and expanded equipment boxes covered.')
    # A valid pair-only full character with the weapon above slot 1999.
    expanded=trials[1]
    tmp=bytearray(expanded[0])
    tmp[M.RESERVED+12]=M.FULL
    case=(bytes(tmp),None,expanded[2],expanded[3])
    x,dd=files([case])
    g=Game(new,x,dd).boot()
    assert g.slot(0)[piece(0):piece(0)+36]==case[3][piece(0):piece(0)+36]
    g.hook('write',R4=MGR)
    assert g.image()==x
    for mode in ('bad','sequence','link','disabled'):
        x,dd=files([case])
        x=bytearray(x)
        if mode=='bad':dd[patchname(0,'_eq1')][18]^=1
        if mode=='sequence':x[SLOT_OFF[0]+M.RESERVED+13]+=1
        if mode=='link':x[SLOT_OFF[0]+M.RESERVED+4]^=1
        g=Game(new,bytes(x),dd,big=mode!='disabled').boot()
        assert g.image()==x,mode
    print('PASS  Paired equipment file without main split, invalid pair, wrong sequence, wrong character and disabled extended box.')
    print('ARM tests use synthetic save images and emulated filesystem calls. No personal saves or Suyu session used.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Tests require Python assertions.')
    old=read(Path(sys.argv[1]))
    assert digest(old)==BASE
    new=read(OUT)
    assert new==make(old)
    checks(old,new)
