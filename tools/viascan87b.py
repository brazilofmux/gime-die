# Scan the averaged picture with all via shapes. usage: viascan87b.py dir y0 y1 out.npy ; rows x, y, best match, hole depth (ring - centre, in units of local contrast)
import numpy as np,sys; from scipy import ndimage as nd; from scipy.signal import fftconvolve
S,y0,y1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A=np.load(S+'/avg87.npy',mmap_mode='r'); H,W=A.shape; T=np.load('tools/via87_templates.npy'); R=15
yy,xx=np.mgrid[-R:R+1,-R:R+1]; rr=np.hypot(yy,xx); M=(rr<=13).astype('f4'); N=M.sum(); c=(rr<2.5)/(rr<2.5).sum(); r=(rr>5)&(rr<8); con=(r/r.sum()-c).astype('f4')
f=lambda k,g: fftconvolve(g,k[::-1,::-1],mode='same'); out=[]
for y in range(y0,y1,2000):
    for x in range(0,W,2000):
        a,b=max(y-40,0),max(x-40,0); g=np.array(A[a:min(y+2040,H),b:min(x+2040,W)],dtype='f4'); g-=130
        s=f(M,g); sd=np.sqrt(np.maximum(f(M,g*g)-s*s/N,N*9)); q=np.max([f(t,g) for t in T],0)/sd; d=f(con,g)/(sd/np.sqrt(N)); sc=q+.15*d
        pk=(sc==nd.maximum_filter(sc,19))&(q>.55)&(d>.2); j,i=np.nonzero(pk)
        for jj,ii in zip(j,i):
            if y<=jj+a<min(y+2000,y1) and x<=ii+b<x+2000: out.append((ii+b,jj+a,q[jj,ii],d[jj,ii]))
np.save(sys.argv[4],np.array(out,dtype='f4'))
