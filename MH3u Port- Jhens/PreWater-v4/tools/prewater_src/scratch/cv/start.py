from pathlib import Path
s=Path('Coastal-Volcano/src')
p=s/'fields.py';old=Path('Sandy-Plains-v8/src/fields.py').read_text()
part=old[:old.index('def routes')].replace('m02','m05')
part+="""
DISPLAY=[0,2,1,3,5,6,4,7,8,10,9]
COUNT=11
def centers(elf):
    return [struct.unpack_from('>2f',elf,0xfb0714+24*i) for i in range(COUNT)]
def routes(elf):
    for a in range(COUNT):
        o=struct.unpack_from('>I',elf,0xfb0690+a*4)[0]-0x10000000+0xde4360
        while elf[o]!=255:
            dest,var,flag,x,y,z,r,h,_,_,_,tx,ty,tz,yaw=struct.unpack_from('>BBH11fI',elf,o)
            yield a,dest,var,flag,(x,y,z),r,h,(tx,ty,tz),yaw
            o+=52
"""
part+=old[old.index('def sb('):old.index('# Internal Wii')].replace('m02','m05').replace('o=0xa4+28*na+176','o=0xa4+80*(p-1)+28*na+176')
p.write_text(part)
