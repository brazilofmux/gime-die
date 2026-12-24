# Looks for sideways jumps inside a stitched 50x image: x shift between the bands just above and below each y. usage: stitchjump86.py w2s
# prints (y, shift, match with the shift, match without)
import sys, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
import os; G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tiles86'; O={l.split()[0]:(int(l.split()[1]),int(l.split()[2])) for l in open(f'{G}/stitch_origins.txt') if l.strip() and l[0]!='#'}
n=sys.argv[1]; ox,oy=O[n]; im=Image.open(f'{G}/{n}.png').convert('L'); K=2.52; W=int(im.width/K); H=int(im.height/K)
im=im.resize((W,H),Image.BILINEAR); a=np.asarray(im,np.float32)
def prof(y0,y1,x0,x1):
    b=a[y0:y1,x0:x1]; p=np.median(b,0); return p-np.convolve(p,np.ones(121)/121,'same')
for wx in range(0,W-500,500):
  out=[]
  for y in range(150,H-150,30):
    p=prof(y-45,y-5,wx,wx+700)[100:-100]; q=prof(y+5,y+45,wx,wx+700)
    if p.std()<5: continue
    best=max(((np.corrcoef(p,q[100+s:100+s+len(p)])[0,1],s) for s in range(-95,96)),default=None)
    z=np.corrcoef(p,q[100:100+len(p)])[0,1]
    if best and abs(best[1])>12 and best[0]>.6 and best[0]-z>.3: out.append((y+oy,best[1],round(float(best[0]),2),round(float(z),2)))
  if out: print(n,'x',wx+ox,wx+ox+700,out)
