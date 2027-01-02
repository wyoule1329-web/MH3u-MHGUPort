"""Local collision tuning for em003_12. Units are model-space coordinates."""
from scan import up,pk
from struct import pack_into as wr
import combat
# Vertical and forward offsets at each end are independent in GU.
def volumes(raw):
 d=bytearray(raw)
 for i in range(31):
  n,p=up('<II',raw,16+8*i)
  for a in range(p,p+n*48,48):
   b,c,shape=up('<3H',d,a)
   r=up('<f',d,a+12)[0]
   if i in (20,25):
    # Ground burst tied to the local floor. The old sac followed a
    # spine joint and travelled with the wind-up.
    d[a:a+48]=pk('<3H6x4f4x3f4x',255,0,0,465 if i==20 else 405,0,67,-65,0,0,0)
    continue
   if i in (3,5,17,21,22,28):
    r=min(224 if b==1 else 128 if b==3 else 87,r)
    if b in (7,11):
     wr('<3f',d,a+16,0.,0.,0.)
     wr('<3f',d,a+32,0.,0.,0.)
   if i in (0,16,18,23,24,29,30):r=min(r,145 if b==3 else 122 if b==102 else 103)
   if i in (4,14):r=min(r,86 if b==140 else 102 if b==141 else 132)
   if i in (26,27):r=min(r,103 if b!=2 else 159)
   wr('<f',d,a+12,r)
 return bytes(d)
# Remove trailing hits during recovery and presses that hurt on the way up.
windows={17:(0,25),24:(56,15),27:(114,27),29:(79,20),30:(2,16),31:(0,42),
 34:(0,32),39:(53,29),40:(66,22),41:(80,21),42:(2,18),43:(56,15),44:(60,25),
 45:(64,23),46:(115,30),48:(138,33),52:(83,23),53:(114,25),54:(130,22),
 55:(64,36),61:(194,17),62:(0,24),63:(172,34),64:(0,32)}
def contact(raw):
 d=bytearray(raw)
 for i,times in windows.items():wr('<HH',d,16+32*i,*times)
 return bytes(d)
def shell(i,raw):
 d=bytearray(raw)
 for j in range(up('<I',d,8)[0]):
  n,o=up('<II',d,16+8*j)
  assert n==1
  radius=up('<f',d,o+12)[0]
  wr('<f',d,o+12,min(radius, [225,210,175,220,48][j] if i==448 else 84))
  if i==448 and j==4:
   # The inherited electric wall extended 1,500 units on either side.
   wr('<f',d,o+24,136.);wr('<f',d,o+40,-136.)
 return bytes(d)
