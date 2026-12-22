from test5 import *
a=zipfile.ZipFile('Lucent-v4/build/MH3U-Port-Lucent-v4.zip').read(ROOT+SUB)
b=zipfile.ZipFile('Lucent-v5/build/Lucent-v5-update.zip').read(ROOT+SUB)
changed={i for i,(x,y) in enumerate(zip(a,b)) if x!=y}
allowed=set(range(256+CALL,260+CALL))|set(range(256+HOOK,256+HOOK+104))|set(range(256+RECORD,256+RECORD+468))
print('else', [hex(k) for k in sorted(changed-allowed)][:40])
print('hdr',[(v[160:192]==sha256(v[256:256+0x184000]).digest())for v in [a,b]])
check_module(b,a,Path('scratch/gu/nativeNX'))
