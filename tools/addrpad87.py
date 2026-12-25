# Median of the eleven right-edge address pads of the 1987 (A5-A15), metal and acid, round the extra transistor.  usage: addrpad87.py outdir   (from the repo root)
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=__import__('sys').argv[1]; ys=[9842,10962,12110,13160,14350,15400,16520,17640,18718,19880,21000]
X0,X1=21880,22480; h=170; Y0=16520
for nm in ('avg87','a3'):
    a=np.load(f'scratch/w87/{nm}.npy',mmap_mode='r'); g=lambda y,m:np.asarray(a[y-h-m:y+h+80+m,X0-m:X1+m],float)
    ref=g(Y0,0); hp=lambda z:z-nd.gaussian_filter(z,15); R=np.fft.rfft2(hp(ref)); out=[]
    for y in ys:
        best=g(y,40); q=best[40:-40,40:-40]; F=np.fft.fftshift(np.fft.irfft2(R*np.conj(np.fft.rfft2(hp(q))),ref.shape)); c=np.array(F.shape)//2; w=F[c[0]-40:c[0]+41,c[1]-40:c[1]+41]; dy,dx=np.unravel_index(w.argmax(),w.shape); dy-=40;dx-=40
        z=best[40-dy:40-dy+ref.shape[0],40-dx:40-dx+ref.shape[1]]; r=np.corrcoef(z.ravel(),ref.ravel())[0,1]; print(nm,y,dy,dx,round(r,2))
        if r>.35: out.append((z-z.mean())/z.std())
    m=np.median(out,0); np.save(f'{S}/ap_{nm}.npy',m); lo,hi=np.percentile(m,(1,99))
    x0,y0,x1,y1=22000,16400,22330,16700; c=m[y0-(Y0-h):y1-(Y0-h),x0-X0:x1-X0]; k=5
    im=Image.fromarray((np.clip((c-lo)/(hi-lo),0,1)*255).astype('u1')).resize(((x1-x0)*k,(y1-y0)*k),3).convert('RGB'); d=ImageDraw.Draw(im)
    for x in range(x0,x1,50): d.line([((x-x0)*k,0),((x-x0)*k,im.height)],fill=(0,70,120)); d.text(((x-x0)*k+2,0),str(x),fill=(255,255,0))
    for y in range(y0,y1,50): d.line([(0,(y-y0)*k),(im.width,(y-y0)*k)],fill=(0,70,120)); d.text((0,(y-y0)*k),str(y),fill=(255,255,0))
    im.save(f'{S}/ap_{nm}.png')
