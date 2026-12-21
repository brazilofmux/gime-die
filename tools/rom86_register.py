# Register the ROM region of another 1986 image onto acid1's ROM, then re-read all 64x80 cells.
# usage: rom86_register.py other.tif x0 y0 x1 y1 scratchdir   (crop box in other image containing the ROM)
import sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tifmap import tifmap
from PIL import Image
from scipy import ndimage as nd
S=sys.argv[6]
ref=tifmap('1986 GIME/gime86acid1.tif')
RX0,RY0,RX1,RY1=3800,17000,8950,19700
R=ref[RY0:RY1,RX0:RX1].astype(np.float32).mean(2)
o=tifmap(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[2:6])
C=np.ascontiguousarray(o[y0:y1,x0:x1])
def pitch(g):  # contact pitch along x via autocorrelation of column profile, in rotated frame
    v=g.mean(0); v=v-v.mean(); ac=[np.dot(v[:-k],v[k:])/len(v[k:]) for k in range(20,60)]
    return 20+int(np.argmax(ac))
def ds(g,f=4): return nd.zoom(g,1/f,order=1)
Rd=ds(R); Rd=(Rd-Rd.mean())/Rd.std()
best=None
for k in range(4):
    for flip in (0,1):
        Cr=np.rot90(C,k); Cr=Cr[:,::-1] if flip else Cr
        g=Cr.astype(np.float32).mean(2)
        sc=32.8/pitch(g)
        for s in (sc*0.99,sc,sc*1.01):
            gd=ds(nd.zoom(g,s,order=1)); gd=(gd-gd.mean())/gd.std()
            if gd.shape[0]<Rd.shape[0] or gd.shape[1]<Rd.shape[1]: continue
            F=np.fft.irfft2(np.fft.rfft2(gd)*np.conj(np.fft.rfft2(Rd,gd.shape)),gd.shape)
            iy,ix=np.unravel_index(np.argmax(F),F.shape); val=F[iy,ix]/Rd.size
            if best is None or val>best[0]: best=(val,k,flip,s,iy*4,ix*4)
print('best corr %.3f rot90 k=%d flip=%d scale=%.4f offset y=%d x=%d'%best)
val,k,flip,s,oy,ox=best
Cr=np.rot90(C,k); Cr=Cr[:,::-1] if flip else Cr
T=np.stack([nd.zoom(Cr[...,c].astype(np.float32),s,order=1) for c in range(3)],-1)
# refine offset at full res around the coarse match using a central patch
g=T.mean(2); py,px=1000,1500; P=R[py:py+400,px:px+600]; P=(P-P.mean())/P.std()
bb=None
for dy in range(-8,9):
    for dx in range(-8,9):
        Y,X=oy+py+dy,ox+px+dx; W=g[Y:Y+400,X:X+600]
        if W.shape!=P.shape: continue
        v=((W-W.mean())/W.std()*P).mean()
        if bb is None or v>bb[0]: bb=(v,dy,dx)
print('refined corr %.3f dy %d dx %d'%bb); oy+=bb[1]; ox+=bb[2]
np.save(S+'/T.npy',T); np.save(S+'/Toff.npy',np.array([oy-RY0,ox-RX0]))  # ref abs (y,x) -> T (y+oy-RY0... )
