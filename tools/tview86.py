# Render library templates stacked vertically at Kx with labels: tview86.py out.png K rank rank ...
import sys, glob, os
from PIL import Image, ImageDraw
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=G + '/cells86/templates'; K=float(sys.argv[2]); ims=[]
for r in map(int,sys.argv[3:]):
    f=glob.glob(f'{OUT}/T{r:03d}_type*.png')[0]; im=Image.open(f); im=im.resize((int(im.width*K),int(im.height*K)),Image.LANCZOS)
    c=Image.new('RGB',(im.width,im.height+26),'white'); c.paste(im,(0,26)); ImageDraw.Draw(c).text((6,4),f'T{r}',fill='black'); ims.append(c)
W=max(i.width for i in ims); H=sum(i.height for i in ims)+10*len(ims); S=Image.new('RGB',(W,H),'white'); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height+10
S.save(sys.argv[1])
