# Register each 1986 50x archive (as a grid mosaic of its thumbnails) against gime86metal.tif to get its offset.
import glob, sys, json, os, numpy as np
ROOT = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage as nd
S=(os.environ.get('GIME_SCRATCH') or os.path.join(ROOT, 'scratch')) + '/'; os.makedirs(S, exist_ok=True)
k=4; tw,th=780//k,520//k; sx,sy=604/k,408/k; s=0.63          # mosaic px per g2 px (g2 = metal/2)
g=np.load(ROOT+'/tiles86/g2.npy',mmap_mode='r')
G=np.asarray(Image.fromarray(np.asarray(g,np.float32)).resize((int(g.shape[1]*s),int(g.shape[0]*s)),Image.BILINEAR),np.float32)
hp=lambda a: a-nd.gaussian_filter(a,15)
Gh=hp(G); out={}
for a in [int(x) for x in sys.argv[1:]]:
    fs=sorted(glob.glob(f'{ROOT}/tiles86/thumbs/a{a}/*.jpg'))
    W=int(sx*56+tw); H=int(sy*4+th); m=np.zeros((H,W),np.float32)
    for i,f in enumerate(fs):
        r,c=divmod(i,57); x=int(round(sx*(56-c))); y=int(round(sy*(4-r)))
        m[y:y+th,x:x+tw]=np.asarray(Image.open(f).convert('L').resize((tw,th)),np.float32)
    M=hp(m)
    # expected y (mosaic coords of G): from archive-1 fit
    ey=int((22502/2*s) - (a-1)*5*sy)
    y0=max(0,ey-300); y1=min(G.shape[0],ey+H+300)
    Gs=Gh[y0:y1]
    Hh=Gs.shape[0]+H; Ww=Gs.shape[1]+W
    r=np.fft.irfft2(np.fft.rfft2(Gs,(Hh,Ww))*np.conj(np.fft.rfft2(M,(Hh,Ww))),(Hh,Ww))
    iy,ix=np.unravel_index(np.argmax(r),r.shape); snr=float(r.max()/r.std())
    my=(y0+iy)/s*2; mx=ix/s*2                     # metal-native coords of mosaic top-left
    out[a]=(mx,my,snr); print(a,'mosaic top-left at metal',round(mx),round(my),'expected y',round(22502-(a-1)*5*408/1.26),'snr',round(snr,1),flush=True)
import os
P=ROOT + '/tiles86/reg50.json'
old=json.load(open(P)) if os.path.exists(P) else {}
old.update({str(k):v for k,v in out.items()})
json.dump(old,open(P,'w'),indent=1)
