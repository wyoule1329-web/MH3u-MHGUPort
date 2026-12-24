from pathlib import Path
import subprocess
from xml.sax.saxutils import escape
for fn in ['view','wep','set559','set560']:
 subprocess.run(['magick',fn+'.ppm',fn+'.png'],check=True)
s=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1540" height="1300">']
dark='#183b3f';red='#964027';ink='#2a3235';bg='#f8f6ef'
def rect(x,y,w,h,c):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(txt,x,y,size,c,serif=False,anchor='start',weight=400,ls=0):
 s.append(f'<text x="{x}" y="{y}" style="font-family:{"Liberation Serif" if serif else "DejaVu Sans"};font-weight:{weight};font-size:{size}px;letter-spacing:{ls}px;fill:{c};text-anchor:{anchor}">{escape(txt)}</text>')
def pic(f,x,y,w,h):
 s.append(f'<image xlink:href="{f}.png" x="{x}" y="{y}" width="{w}" height="{h}"/>')
rect(0,0,1540,1300,bg)
pic('view',563,18,963,565)
rect(0,0,1540,11,red)
label('MH3uV2    /    PREWATER v4',56,71,20,red,weight=700,ls=3)
label('Jhen Mohran',51,189,83,dark,True,weight=700)
label('Rumble in the Great Desert',54,248,40,ink,True)
rect(56,283,473,2,'#cebaa0')
for j,(title,detail) in enumerate([('RANK','G4  ·  Hub'),('LOCALE','Great Desert'),('TIME','35 minutes'),('OBJECTIVE','Slay or repel')]):
 label(title,56,335+54*j,17,red,weight=700,ls=1.5)
 label(detail,225,335+54*j,25,dark)
rect(0,600,1540,62,dark)
label('GRAND YAMATO    /    BLADEMASTER',54,641,21,bg,weight=700,ls=2)
label('GRAND MUTSU    /    GUNNER',810,641,21,bg,weight=700,ls=2)
pic('set559',36,678,700,175);pic('set560',804,678,700,175)
rect(770,681,1,176,'#cebaa0')
rect(52,878,1436,2,'#cebaa0');label('JHEN WEAPONS',54,925,21,red,weight=700,ls=3)
pic('wep',49,941,1442,206)
for i,pair in enumerate([('Jhen','Kodachi'),('Jhen Mohran','Hammer'),('Jhen','Dracannon'),('Yi Duan',''),('Celestial','Demonbind'),('Jhen','Mortalis'),("Worldseer’s",'Bow')]):
 for j,line in enumerate(pair):
  label(line,152+i*206,1176+30*j,25,dark,True,'middle',700)
rect(0,1243,1540,57,dark)
label('Model preview from the converted game files',53,1279,19,bg)
label('QUEST 11160    /    V1',1482,1279,17,bg,anchor='end',weight=700,ls=2)
s.append('</svg>')
Path('preview.svg').write_text(''.join(s))
subprocess.run(['inkscape','preview.svg','--export-filename=Jhen-preview.png'],check=True)
