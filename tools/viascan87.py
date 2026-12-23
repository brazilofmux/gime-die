# All vias of one 1987 metal picture. usage: viascan87.py picture.npy out.npy     rows: x, y, match, ring minus centre
# Match = normalised correlation with tools/via87_template.npy inside a round window. A wire crossing is bright in the middle, a via is dark.
import numpy as np, sys, os
from scipy import ndimage as nd
from scipy.signal import fftconvolve
T=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'via87_template.npy')); R=T.shape[0]//2
yy,xx=np.mgrid[-R:R+1,-R:R+1]; rr=np.hypot(yy,xx); m=rr<=13; M=m.astype('f4'); N=M.sum()
t=(T-T[m].mean())*M; t=(t/np.sqrt((t*t).sum())).astype('f4'); f=lambda k,q: fftconvolve(q,k[::-1,::-1],mode='valid')
c0=(rr<2.5)/(rr<2.5).sum(); r0=((rr>5.5)&(rr<8.5)); r0=r0/r0.sum(); con=(r0-c0).astype('f4')
A=np.load(sys.argv[1],mmap_mode='r'); H,W=A.shape; Q=2000; out=[]
for y in range(0,H-2*R,Q):
    for x in range(0,W-2*R,Q):
        y0,x0=max(y-12,0),max(x-12,0); a=np.array(A[y0:min(y+Q+2*R+12,H),x0:min(x+Q+2*R+12,W)],dtype='f4'); a-=a.mean()
        s=f(M,a); v=np.maximum(f(M,a*a)-s*s/N,N*9); c=f(t,a)/np.sqrt(v); d=f(con,a)
        pk=(c==nd.maximum_filter(c,19))&(c>0.55); j,i=np.nonzero(pk); keep=(j+y0>=y)&(j+y0<y+Q)&(i+x0>=x)&(i+x0<x+Q)
        for jj,ii in zip(j[keep],i[keep]): out.append((x0+ii+R,y0+jj+R,c[jj,ii],d[jj,ii]))
np.save(sys.argv[2],np.array(out,dtype='f4')); print(sys.argv[1],len(out))
