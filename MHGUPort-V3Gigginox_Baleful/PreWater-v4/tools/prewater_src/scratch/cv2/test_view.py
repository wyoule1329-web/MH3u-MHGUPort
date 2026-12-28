from look import *
a=8
b=Path(f'scratch/cv2/test/a{a:02}.arc').read_bytes()
ms=compare.load(a,b)
im=Image.new('RGB',(1200,6*215))
for i in range(12):
 yaw=i*30
 for j,pos in enumerate(((-1100,380,1240),(3250,265,2190))):
  im.paste(compare.render(ms,pos,yaw,.02 if j==0 else -.245,(300,215)),((i%4)*300,(i//4+3*j)*215))
im.resize((932,995)).save('scratch/cv2/sweep.png')
