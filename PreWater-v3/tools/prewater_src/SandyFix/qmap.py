from survey import *
de={f.u(v9,o):(o,f.u(v9,o+4))for o in range(0x1a95d8,0x1a95d8+12*179,12)}
if __name__=='__main__':
 print('DE',len(de),[(q,a)for q,(o,a)in de.items()if a not in order or not a], 'other',[(q,target(q)[:18])for q in reg if q not in de and q not in custom and 100<q<20000])
 for star in range(11,15):
  print('star',star,', '.join(f'{q}:{target(q)[:12]}>{a}'for q,(o,a)in de.items()if getb(q)and getb(q)[18]==star))
 print('IPS',[(hex(k),len(b),hex(f.u(b)))for k,b in validate2.ips(latest(f.IPS)).items() if abs(k-0x6f9644)<32])
 for p in (0x17a700,0x178e00,0x1530dc):
  dis(p,40)
