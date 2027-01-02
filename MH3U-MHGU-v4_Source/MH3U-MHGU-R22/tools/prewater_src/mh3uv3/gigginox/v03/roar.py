"""Read one-shot mono DSP from Gigginox's NX wave resource for local listening."""
import wave,struct
import numpy as np
from actor import ROOT, ARC, read,up
def pcm(d):
 count,hz=up('<II',d,96);assert hz==48000
 coeff=up('<16h',d,24)
 samples=np.empty(count,dtype='<i2');a=b=i=0
 for start in range(120,120+up('<I',d,8)[0],8):
  h=d[start]
  scale=1<<(h&15)
  ca,cb=coeff[(h>>4)*2:(h>>4)*2+2]
  for j in range(14):
   nib=(d[start+1+j//2]>>(0 if j&1 else 4))&15
   if nib>=8:nib-=16
   value=((nib*scale<<11)+ca*a+cb*b+1024)>>11
   a,b=min(32767,max(-32768,value)),a
   samples[i]=a;i+=1
   if i==count:return samples
 raise ValueError('short DSP input')
def save(path,a):
 with wave.open(str(path),'wb')as f:
  f.setparams((1,2,48000,len(a),'NONE','PCM'));f.writeframes(a.astype('<i2').tobytes())
if __name__=='__main__':
 r=read((ROOT/ARC).read_bytes())[1]
 a=pcm(next(d for k,t,d in r[16:59]if k.endswith('vo_bind')))
 print(len(a),a.min(),a.max(),np.sqrt(np.mean(a.astype(float)**2)))
 save('Gigginox-roar.wav',a)
