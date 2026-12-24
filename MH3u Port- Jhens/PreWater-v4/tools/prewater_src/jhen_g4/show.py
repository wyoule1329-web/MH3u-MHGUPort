"""Visual QA from the converted archives. Compile qc.cpp first as in README."""
from sheet import *
import render as mod
from gearinfo import hspec
mod.JARC=HARC
output('hero.ppm',picture(angle=-40,sz=2700,tilt=-18,sand=False)[610:2090])
for j in [561,562]:
 z=[getpic(f'arc/player/com/{g}/{j}/{part}.arc',23) for g in 'mf' for part in ('helm','body')]
 output('set'+str(j)+'.ppm',np.hstack(z))
for n,i,slot in hspec:
 output('wp'+str(n)+'.ppm',getpic(f'arc/weapon/w{n:02}/{slot:03}.arc',52 if n==1 else 69))
r=read((ROOT/'arc/weapon/w01/063.arc').read_bytes())[1]
img=tex.decode(r[0][2]).copy();img[:,:,3]=255
output('shield.ppm',render(tm.parse(r[-1][2]),tex.encode_gu(img,'rgba8',1),angle=30,tilt=-72,sz=420))
atlas=tex.decode((ROOT/'mhgu_de/micon_hd.tex').read_bytes())
Image.fromarray(atlas[:144,144:288]).save('mark.png')
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape
for fn in ['hero','set561','set562','wp1','wp4','shield']:
 subprocess.run(['magick',fn+'.ppm',fn+'.png'],check=True)
s=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1520" height="1250">']
dark='#232348';red='#654a93';ink='#39364a';bg='#f8f6ef'
def rect(x,y,w,h,c):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(txt,x,y,size,c,serif=False,anchor='start',weight=400,ls=0):
 s.append(f'<text x="{x}" y="{y}" style="font-family:{"Liberation Serif" if serif else "DejaVu Sans"};font-weight:{weight};font-size:{size}px;letter-spacing:{ls}px;fill:{c};text-anchor:{anchor}">{escape(txt)}</text>')
def pic(f,x,y,w,h):
 s.append(f'<image xlink:href="{f}.png" x="{x}" y="{y}" width="{w}" height="{h}"/>')
rect(0,0,1520,1250,bg)
pic('hero',508,28,1010,554)
rect(0,0,1520,12,red)
pic('mark',57,58,82,82)
label('G4    /    GREAT DESERT',166,95,20,red,weight=700,ls=2)
label('Festival on the Sea of Sand',165,131,29,ink,True)
label('Hallowed',50,254,94,dark,True,weight=700)
label('Jhen Mohran',50,344,91,dark,True,weight=700)
rect(56,391,418,2,'#bfb6d1')
label('Night siege   ·   35 minutes',56,448,29,ink)
label('Slay or repel',56,495,29,ink)
rect(0,583,1520,61,dark)
label('YAMATO  /  HYUGA PRIME',54,623,21,bg,weight=700,ls=2)
label('BLADEMASTER',709,623,17,'#c8bde2',anchor='end',weight=700,ls=1)
label('MUTSU  /  AMAGI PRIME',804,623,21,bg,weight=700,ls=2)
label('GUNNER',1466,623,17,'#c8bde2',anchor='end',weight=700,ls=1)
pic('set561',35,668,700,175);pic('set562',785,668,700,175)
rect(760,660,1,200,'#bfb6d1')
rect(54,882,1412,2,'#bfb6d1')
pic('wp1',46,969,260,260);pic('shield',103,906,142,142);pic('wp4',778,911,260,260)
label('SWORD AND SHIELD',326,976,18,red,weight=700,ls=1)
label('Iris Earthkiller',324,1032,36,dark,True,weight=700)
label('Earthsbane Gladiolus',324,1079,36,dark,True,weight=700)
label('HEAVY BOWGUN',1054,976,18,red,weight=700,ls=1)
label('Hallowed Dracannon',1052,1032,36,dark,True,weight=700)
rect(0,1188,1520,62,dark)
label('Offline model preview from the converted game files',54,1227,20,bg)
label('MH3uV2    /    QUEST 11161    /    V4',1466,1227,17,bg,anchor='end',weight=700,ls=2)
s.append('</svg>')
Path('preview.svg').write_text(''.join(s))
subprocess.run(['inkscape','preview.svg','--export-filename=Hallowed-Jhen.png'],check=True)
