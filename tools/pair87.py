# Transistor photo (87acid3) beside the averaged metal, lined up, with row marks. usage: pair87.py dir column y0 y1 scale out.png [a3|a5|a2|a4] [dx,dy]
import numpy as np,sys; from PIL import Image,ImageDraw; from scipy import ndimage as nd
S,c,y0,y1,k,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),sys.argv[6]; ac=sys.argv[7] if len(sys.argv)>7 else 'a3'
X=int(np.load(f'{S}/c87_{c:02d}.npz')['x']); A=np.load(f'{S}/{ac}.npy',mmap_mode='r'); M=np.load(S+'/avg87.npy',mmap_mode='r'); w=185
a=np.array(A[y0:y1,X-w:X+w],dtype='f4'); 
dx,dy=(int(v) for v in sys.argv[8].split(',')) if len(sys.argv)>8 else (5,1)      # metal = acid + (dx, dy); read it off the filler cells at both ends
m=np.array(M[y0+dy:y1+dy,X-w+dx:X+w+dx]); H=int((y1-y0)*k); W=int(2*w*k)
im=Image.new('RGB',(2*W+70,H)); im.paste(Image.fromarray(a.astype('u1')).resize((W,H),Image.BICUBIC).convert('RGB'),(0,0)); im.paste(Image.fromarray(m).resize((W,H),Image.BICUBIC).convert('RGB'),(W+70,0)); d=ImageDraw.Draw(im)
for y in range((y0//50+1)*50,y1,50): Y=(y-y0)*k; d.line((W,Y,W+12,Y),fill='yellow'); d.text((W+16,Y-6),str(y),fill='yellow'); d.line((W+58,Y,W+70,Y),fill='yellow')
im.save(out)
