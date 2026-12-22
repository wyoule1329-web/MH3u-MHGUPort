from three import *
def font(pack):
 for n,t,d in arc3(pull(f'arc/ID/ID_{pack}_eng.arc')):
  if d[:4]==b'\0DMG':
   yield n.split('/')[-1].split('_eng')[0],d
if __name__=='__main__':
 for pack in ['com','cus','res','resi','stmenu']:
  for n,d in font(pack):
   if n in ['Item00','ItemDetail'] or re.search(b'Eclipse|Lambent|Lucent|Moonshard|Narga',d):
    print(n,len(d),struct.unpack_from('>7I',d,4),d.find(b'Lambent'),d.find(b'Eclipse'))
def g3(d):
 n,_,size=struct.unpack_from('>3I',d,24)
 return [s.decode('utf8','replace') for s in d[-size:].split(b'\0')[:n]]
