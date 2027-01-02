from state import *
import re,capstone
def msg(b):return [i.decode()for i in b[-f.u(b,32):].split(b'\0')]
def dis(a,l):
 b=live(f.SUB)[256:]
 for i in capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM).disasm(b[a:a+l],a):print(f'{i.address:x}',i.mnemonic,i.op_str)
if __name__=='__main__':
 d=tables();a=d.text[0];elf=ELF.read_bytes()
 for key in ('MapName','itemData','armorSeriesData','skillTypeData','weapon02MsgData','weapon07MsgData','weapon01MsgData','weapon10MsgData'):
  names=msg(d.stock[key+'_eng'])
  step={'MapName':1,'itemData':2,'armorSeriesData':10,'skillTypeData':2}.get(key,6)
  print(key,[(i,n) for i,n in enumerate(names[::step]) if key=='MapName' and i<27 or re.search('narga|urag|ga[a]n|hidden|jaw|diap|bomber|guard$|evasion|razor sharp|crit|evade|stamina|expert|tremor|tenderizer|focus|fastcharge|hearing|deodor|autoguard|biology',n,re.I) and len(n)<26])
 for j,k in [(0,'Lsword'),(1,'Sword'),(2,'Hammer'),(3,'Lance'),(7,'Lsword2'),(8,'Axe'),(9,'Gunlance'),(10,'Bow'),(11,'WSword'),(12,'Pipe')]:
  print(k,[(i,name)for i,name in enumerate(a[k]) if re.search('urag|grong|crim|baggi|green|narg|swift|hidden|steel|giga|jaw|rage|gigga|virid|aved|hidd|impac|smelt|hammer|smash|roll|volca|carap|crush|slime|jade|barioth|blade of|gigas|pound',name,re.I) or re.search('uragaan|green narga',a[k+'_Exp'][i],re.I)][:32])
 for j,(k,idx) in enumerate(zip([4,0,1,2,3],[273,277,270,274,276])):
  print(k,[(a[f.PARTS[j][0]][i],elf[p:p+24].hex())for i in [idx,idx+1,idx+38,idx+39]for p in [equip.ptable(elf,0xf05be8+k*4)+24*i]])
 for p in Path('scratch/sp5/gu/nativeNX/loc/arc/quest').glob('*.arc'):
  rows=list(arc(p.read_bytes()));b=rows[-1][2]
  if b[20]in (6,106): print(p.stem,b[18],[n.split('/')[-1] for n,t,_ in rows if 'z_m06'in n or 'm06em037'in n])
 print('pool checks')
 b=live(f.SUB)[256:]
 print([hex(i) for i in range(0,len(b)-4,4) if b[i:i+2]==b'\x06\x09' or b[i:i+4]==b'\0\0\x18\0'][:32])
