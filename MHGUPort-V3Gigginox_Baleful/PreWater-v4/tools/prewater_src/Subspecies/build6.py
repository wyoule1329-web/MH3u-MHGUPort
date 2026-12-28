from actors6 import *
from hunts6 import *
from forge6 import buildgear6
import ship,armor
packs=['SteelGreen-1-Core.zip','SteelGreen-2-Steel-Uragaan.zip','SteelGreen-3-Green-Nargacuga.zip','SteelGreen-4-Equipment.zip']
def core():
 data={f.SUB:module6(),f.IPS:ips6(),f.TUNDRA:buildgear6()}
 data.update(artwork())
 for q in FAMILIES:data.update(hunt6(q))
 return data
def equipment():
 return dict([*armor.outfit(),*armor.weapons()])
def build():
 for i,action in enumerate([core,lambda:dict([actor6(STEEL)]),lambda:dict([actor6(GREEN)]),equipment]):
  file=Path(packs[i])
  if len(sys.argv)>1 and str(i+1) not in sys.argv[1:]:continue
  files=action()
  ship.write(file,files)
if __name__=='__main__':build()
