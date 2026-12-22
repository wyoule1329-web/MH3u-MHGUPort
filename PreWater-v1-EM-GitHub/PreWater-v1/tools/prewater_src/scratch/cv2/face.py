from look import *
ms=compare.load(8,Path('scratch/cv2/test/a08.arc').read_bytes())
im=Image.new('RGB',(1200,6*170))
for i in range(24):
 dx=[-3450,-2770,-1550,50,1330,2490,3200,3750][i%8]
 dz=2600 if i%8 in (2,3,4) else 3020
 dy=375
 yaw=[195,141,225][i//8]
 frame=compare.render(ms,(dx,dy,dz),yaw,-.60,(300,170))
 ImageDraw.Draw(frame).text((8,8),str(i),fill='white',font_size=15)
 im.paste(frame,((i%4)*300,(i//4)*170))
im.resize((900,765)).save('scratch/cv2/face.png')
