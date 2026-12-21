# Flat-field the 50x thumbnails and measure pairwise offsets by phase correlation.
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
def load_set(d):
    fs=sorted(glob.glob(d+'/*.jpg')); ims=np.array([np.asarray(Image.open(f).convert('L'),np.float32) for f in fs])
    flat=np.median(ims,0); flat=nd.gaussian_filter(flat,8)+1
    ims=ims/flat; ims=np.array([i-nd.gaussian_filter(i,20) for i in ims])
    return fs,ims
H,W=520,780
win=np.outer(np.hanning(H),np.hanning(W)).astype(np.float32)
def pc(a,b):
    A=np.fft.fft2(a*win); B=np.fft.fft2(b*win); R=A*np.conj(B); R/=abs(R)+1e-3
    r=nd.gaussian_filter(np.fft.ifft2(R).real,1); i=np.unravel_index(np.argmax(r),r.shape)
    dy,dx=[v if v<s//2 else v-s for v,s in zip(i,r.shape)]; return int(dy),int(dx),float(r.max()/r.std())
if __name__=='__main__':
    fs,ims=load_set(sys.argv[1]); np.save(sys.argv[2],ims)
    for i in list(range(0,6))+list(range(54,60))+list(range(111,116)):
        print(i,i+1,pc(ims[i],ims[i+1]))
    for i in (10,20,30):
        for j in (113-i, 57+i): print('row', i, j, pc(ims[i],ims[j]))
