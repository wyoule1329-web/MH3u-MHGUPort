from look import *
a=8
b=Path(f'scratch/cv2/test/a{a:02}.arc').read_bytes()
ms=compare.load(a,b)
for i,m in enumerate(ms):
 if i<42:print(i,m[4],m[5].split('/')[-1])
im=Image.new('RGB',(1110,8*168))
for j,rem in enumerate(([],['b02'],['b01'],['b05'],['b06','b12'],['b01','b05','b02'],['b06','b12','b01'],['b01','b06','b12','b05','b02'])):
 tx=sorted(set(r[2] for r in __import__('terrain').layers(8)[0])) if j==0 else tx
 for i,(pos,yaw,pitch) in enumerate([((-1600,395,1200),13,.12),((350,360,950),325,.12),((0,365,930),95,.19)]):
  m=[e for e in ms if ('molten' in e[5] or tx[int(e[5].split('_')[-2])].split('-')[-1].split('_BM')[0] not in rem)]
  im.paste(compare.render(m,pos,yaw,pitch,(370,168)),(i*370,j*168))
im.resize((880,1065)).save('scratch/cv2/sky.png')
