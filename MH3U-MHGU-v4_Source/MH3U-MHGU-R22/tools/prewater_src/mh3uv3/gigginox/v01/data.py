from mod import *
from catalog import sections,tables
from collections import defaultdict,Counter
db=defaultdict(list);size=0
for k in vs:
 if not k.startswith('mhgu_de/') or not k.endswith('.bin'):continue
 blob=v(k);size+=(len(blob)+15)//16*16
 for key,ix,n,r,pay in tables(blob):db[key].append((ix,n,k[8:-4],r,pay))
for records in db.values():records.sort(key=lambda i:i[0])
