"""Execute the new code and selected original handlers in Unicorn. No game executable needed."""
from pathlib import Path
import struct, sys, zipfile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP
from runtime import asm,CTX,Q
from port import ROOT
M=0x04000000
G=M-0x2715000
A=0x08000000
R=A+0x1000
ACT=A+0x10000
REC=A+0x20000
END=M+0x240000
TABLE=A+0x40000
MGR=A+0x30000

class Sim:
    def __init__(self,b):
        self.u=u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
        u.mem_map(M,0x300000)
        u.mem_map(G,0x2000000)
        u.mem_map(A,0x200000)
        for i in range(3):
            off,va,n=struct.unpack_from('<III',b,16+i*16)
            u.mem_write(M+va,b[off:off+n])
        # Apply R_ARM_RELATIVE as the module loader does.
        for a in range(M+0x1a9e98,M+0x1a9e98+0x67f0,8):
            assert self.get(a+4)==23
            p=M+self.get(a)
            self.put(p,(M+self.get(p))&0xffffffff)
        assert self.get(M+0x1b1000)==G
        self.put(G+0x188ad90,MGR)
        self.put(ACT+0x1428,REC)
        self.put(ACT+0xb5f0,37)
        self.put(REC+0x2c0,2)
        # Stand in for logging, file existence, and GU allocation. Let the
        # actual quest appender, ID lookup, stage descriptor and path code run.
        for p in [0xfa9c,0x101c0,0xfed0]:
            self.stub(M+p,'mov r0,#1')
        for p in [0xec2c,0x2deb0,0x32ad8,0x151fb4,0x150868]:
            self.stub(M+p,'mov r0,#0')
        for p in (0x37a654,0x37a684,0x37a628):self.stub(G+p,'nop')
        self.stub(G+0x37a5ec,'movw r0,#0\n movt r0,#0x0808')

    def put(self,addr,val):self.u.mem_write(addr,struct.pack('<I',val))
    def get(self,addr):return int.from_bytes(self.u.mem_read(addr,4),'little')
    def stub(self,ptr,code):self.u.mem_write(ptr,asm(ptr,code+'\n bx lr'))
    def call(self,fn,r0=R):
        u=self.u
        u.reg_write(UC_ARM_REG_SP,A+0x1f0000)
        u.reg_write(UC_ARM_REG_LR,END)
        u.reg_write(UC_ARM_REG_R0,r0)
        try:u.emu_start(M+fn,END,count=1000000)
        except Exception:
            print('Failure at',hex(u.reg_read(UC_ARM_REG_PC)-M))
            raise
        assert u.reg_read(UC_ARM_REG_PC)==END
        assert u.reg_read(UC_ARM_REG_SP)==A+0x1f0000
        return u.reg_read(UC_ARM_REG_R0)
    def table(self):
        self.put(R+16,TABLE)
        self.put(TABLE+0x64,2)
        self.put(TABLE+0x6c,TABLE+0x2008)
        self.put(TABLE+0x200c,51)
        self.put(TABLE+0x2018,52)
        def getrows():
            p=self.get(TABLE+0x6c)
            return [(self.get(p+12*i+4),self.get(p+12*i+8)) for i in range(self.get(TABLE+0x64))]
        self.call(0x11784)
        rows=getrows()
        self.call(0x11784)
        assert rows==getrows()
        return rows

