from venom import *
def ips(raw):
 out={};i=5
 while i<len(raw)-4:
  addr,n=struct.unpack_from('>IH',raw,i);out[addr-256]=raw[i+6:i+6+n];i+=6+n
 return out
if __name__=='__main__':
 from PIL import Image
 r=ips(get(f.IPS))
 for a,d in r.items():
  if any(a<=k<a+len(d) for k in [0x5b0bd4,0x5b0ce4,0x5b0b98,0x55ff3c,0x524770,0x526f48,0x67310,0x56ef50,0x3a3178,0x613318])or 0x5b0a00<=a<0x5b0e00:print(hex(a),len(d),d[:12].hex())
 for n in Merge().namelist():
  if '/mhgu_de/'in n and n.endswith('.bin'):
   d=get(n[len(ROOT):])
   print(n.split('/')[-1][:-4],f.h(d,28),next((b[:16].hex() for k,b in f.sections(d) if k==b'NOTE'),'-'),end=' | ')
 print()
 for n,t,b in cafe_arc(CAFE/'arc/ID/ID_res_eng.arc'):
  if 'td_icon_m' in n:
   print(n,b[:16].hex());Image.fromarray(cafe_tex(b)).resize((600,600)).save('scratch/wh/icons.png')
 b=read('mhgu_de/micon_sd.tex');print(tex.parse(b)['fmt']);Image.fromarray(np.asarray(tex.decode(b))).save('scratch/wh/de.png')
