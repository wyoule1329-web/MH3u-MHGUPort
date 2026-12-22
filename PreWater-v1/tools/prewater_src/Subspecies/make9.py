from pathlib import Path
r=Path('Subspecies/runtime8.py').read_text().replace('from shots8 import *','''from actors9 import *
import runtime6,runtime8,fix7
KIND={**KIND,(55,1):2,(42,0):1,(42,1):1}
HOSTS={**HOSTS,55:RUST,42:SAND}
FAMS={**FAMS,55:[1],42:[0,1]}
''')
r=r.replace('def module8','def reload9').replace('RAM+24','RAM+36')
for i in range(40,19,-4):r=r.replace(f'[r7,#{i}]',f'[r7,#{i+12}]')
for i in ('r2','ip','r10','r1'):r=r.replace(f'cmp {i},#5\n',f'cmp {i},#8\n')
r=r.replace('cmpne r2,#37','cmpne r2,#37\n    cmpne r2,#55\n    cmpne r2,#42').replace('cmpne r0,#45','cmpne r0,#45\n    cmpne r0,#55\n    cmpne r0,#42')
r=r.replace('    cmp r5,#45\n    movweq r1,#{STEEL}\n    movwne r1,#{GREEN}', '    bl 0x181f00\n    nop\n    nop').replace(' # Dynamic row',''' put(0x181f00,'''+'''"""cmp r5,#45
    movweq r1,#11293
    bxeq lr
    cmp r5,#37
    movweq r1,#11294
    bxeq lr
    cmp r5,#55
    movweq r1,#11251
    movwne r1,#11252
    bx lr""")
 # Dynamic row''')
r=r[:r.index('if __name__')]
r+=Path('Subspecies/runtime6.py').read_text().split('return bytes(out)\n',1)[1].split('def notes6')[0].replace('3274','3282').replace('3276','3284').replace('ips6','ips9').replace('live(f.IPS)','base(f.IPS)').replace('160 if a==0x55ff3c else 161','162 if a==0x55ff3c else 163')
Path('Subspecies/code9.py').write_text(r)
