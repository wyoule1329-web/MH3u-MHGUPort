from paths4 import *
HIDE,PIEL,CLAW,TALON,SCRAP=range(3311,3316)
SAC,MAW,EXTRACT=465,3307,3309
def reward():
 groups=[[(30,PIEL),(21,TALON),(18,HIDE),(12,MAW),(19,SAC)],[(60,MAW),(20,HIDE),(20,SAC)],[(50,SAC),(30,PIEL),(20,EXTRACT)],[(40,CLAW),(42,TALON),(18,SAC)]]
 data=bytearray(468);wr('<H',data,4,3)
 data[6:10]=bytes([10,20,30,40]);data[24:28]=bytes(map(len,groups))
 pos=42
 for g in groups:
  assert sum(x[0] for x in g)==100
  for chance,item in g+[(255,0)]:
   wr('<BBH',data,pos,chance,int(item!=0),item);pos+=4
 return bytes(data)
def carves(d):
 x=bytearray(d)
 for start,items in [(26,[PIEL,TALON,HIDE,SAC,MAW]),(26+4*d[14],[EXTRACT,CLAW,SAC,PIEL])]:
  total=0
  for j,item in enumerate(items):
   p=start+4*j
   if d[p]==255:break
   assert 3304<=up('<H',d,p+2)[0]<=3309
   wr('<H',x,p+2,item)
   total+=d[p]
  assert total==100
 return bytes(x)
