# Crops of the 1987 die with a coordinate grid: averaged metal, optionally the acid photo below it.  usage: crop87.py x0 y0 x1 y1 out.png [scale] [acid]
import numpy as np,sys,os
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
x0,y0,x1,y1=map(int,sys.argv[1:5]); out=sys.argv[5]; k=float(sys.argv[6]) if len(sys.argv)>6 else 3
I=[]
for n in ['avg87']+(['a3'] if 'acid' in sys.argv else []):
    a=np.array(np.load(f'scratch/w87/{n}.npy',mmap_mode='r')[y0:y1,x0:x1],float); lo,hi=np.percentile(a,(1,99))
    im=Image.fromarray((np.clip((a-lo)/(hi-lo+1e-6),0,1)*255).astype('u1')).resize((int((x1-x0)*k),int((y1-y0)*k)),3).convert('RGB'); d=ImageDraw.Draw(im)
    st=50 if max(x1-x0,y1-y0)<700 else 100
    for x in range(-(-x0//st)*st,x1,st): d.line([((x-x0)*k,0),((x-x0)*k,im.height)],fill=(0,70,120)); d.text(((x-x0)*k+2,0),str(x),fill=(255,255,0))
    for y in range(-(-y0//st)*st,y1,st): d.line([(0,(y-y0)*k),(im.width,(y-y0)*k)],fill=(0,70,120)); d.text((0,(y-y0)*k+1),str(y),fill=(255,255,0))
    I.append(im)
s=Image.new('RGB',(I[0].width,sum(i.height+6 for i in I))); y=0
for i in I: s.paste(i,(0,y)); y+=i.height+6
s.save(out); print(s.size)
