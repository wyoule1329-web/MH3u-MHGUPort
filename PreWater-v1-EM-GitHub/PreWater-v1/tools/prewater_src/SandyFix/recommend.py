from mapout import *
import re
def family(q):
 m=re.search(r'(?i)\b(zinogre|gravios|tigrex|diablos|monoblos|Seltas Queen|Seltas|Nerscylla|Seregios|Lagombi|Rathian|Rathalos|Khezu|Gypceros|Yian Kut-Ku|Congalala|Kecha Wacha|Kirin|Brachydios|Deviljho|Zamtrios|Tetsucabra|Duramboros|Barioth|Najarala|Rajang|Lagiacrus|Daimyo Hermitaur|Barroth|Agnaktor|Kushala Daora|Fatalis|Arzuros|Royal Ludroth|Jaggi|Bulldrome|Giadrome|Velocidrome|Gendrome|Great Maccao|Plesioth|Malfestio|Glavenus|Gammoth|Uragaan|Volvidon|Basarios|Shogun Ceanataur|Nargacuga|Nibelsnarf|Yian Garuga|Remobra|Rhenoplos|Gargwa|Tigrex|Lavasioth|Bnahabra)',ref.get(q,[0]*3+[''])[3])
 return m.group().lower()if m else None
def choices(q,f=None):return [n for n in order if n in ref and ref[n][1]==ref[q][1]and n<20000 and (n<10000)==(q<10000)and family(n) in (f or [family(q)])]
if __name__=='__main__':
 for q,(o,a)in de.items():
  if q>=11100 or q not in ref: continue
  if not family(q)or family(q)!=family(a)or ref[a][1]!=ref[q][1]:print(name(q),ref[q][1],name(a),'->',','.join(str(k)for k in choices(q)[:3]) if family(q)else '-')
