"""Render the v1 and v2 assets through the same offline model viewer."""
from render import *
from pathlib import Path
import subprocess
from xml.sax.saxutils import escape
def proof():
 for j in [1,2]:
  size=3200
  a=picture(angle=70,sz=size,tilt=-14,old=j==1)
  output(f'v{j}.ppm',a[1050:2150])
  subprocess.run(['magick',f'v{j}.ppm','-resize','1480x',f'v{j}.png'],check=True)
 s=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1560" height="1390">']
 def bar(x,y,w,h,col): s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')
 def label(x,y,txt,col,sz,weight=400,face='DejaVu Sans',ls=0):
  s.append(f'<text x="{x}" y="{y}" style="font-family:{face};font-size:{sz}px;font-weight:{weight};fill:{col};letter-spacing:{ls}px">{escape(txt)}</text>')
 bg='#f8f6ef';ink='#15393b';red='#953321'
 bar(0,0,1560,1390,bg)
 bar(0,0,1560,134,ink)
 label(55,91,'Jhen Mohran',bg,72,700,'Liberation Serif')
 label(948,80,'G4   /   RUMBLE IN THE GREAT DESERT',bg,22,700,ls=2)
 for j,l,txt in [(1,137,'V1    /    BEFORE'),(2,716,'V2    /    UPDATED')]:
  label(65,l+57,txt,red if j==1 else ink,24,700,ls=2)
  label(477,l+57,"Dah’ren’s sand strips and extra back geometry" if j==1 else 'MH3U sand mesh and repositioned mining rocks',ink,25)
  s.append(f'<image xlink:href="v{j}.png" x="40" y="{l+65}" width="1480" height="509"/>')
 bar(56,715,1448,2,'#d3c8b5')
 bar(0,1310,1560,80,ink)
 label(55,1358,'Offline model comparison',bg,23,700)
 label(480,1358,'Same pose and camera. In-game lighting and moving effects may differ.',bg,23)
 s.append('</svg>')
 Path('comparison.svg').write_text(''.join(s))
 subprocess.run(['inkscape','comparison.svg','-o','Jhen-G4-v2-Comparison.png'],check=True)
if __name__=='__main__':proof()
