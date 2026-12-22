# Find copies of any stretch of a cell column, in all columns and both ways up, on the transistor-level photo.
# For cells the library split differently from copy to copy (the tall flip-flops). About 25 s.
# usage: ffind86.py column y0 y1 [max lines]     (metal coordinates)
# prints: score column y0 y1 flip
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import viapins86 as V
from scipy import ndimage as nd; from scipy.signal import fftconvolve
from multiprocessing import Pool
G=V.G; H=24298; HW=185
def col(ci):
    c=np.load(f'{G}/cells86/col{ci:02d}.npy',mmap_mode='r'); a=np.asarray(c,np.float32); a=a.mean(2) if a.ndim==3 else a
    a=a[:, 270-HW:270+HW]; a=a[:len(a)//2*2,:HW*2//2*2].reshape(len(a)//2,2,HW,2).mean((1,3))
    return nd.gaussian_filter(a,1)-nd.gaussian_filter(a,14)
DY=20
def row(y): return (H-1-(y+DY-V.fit['dy'][2])-2300)/2
def met(r): return H-1-(2*r+2300)-DY+V.fit['dy'][2]
def ncc(a,t):
    t=t-t.mean(); n=t.size; one=np.ones(t.shape[0])
    s=fftconvolve(a,t[::-1,::-1],mode='valid')[:,0] if a.shape[1]==t.shape[1] else None
    S=np.convolve(a.sum(1),one,'valid'); Q=np.convolve((a**2).sum(1),one,'valid')
    return s/np.sqrt(np.maximum(Q-S*S/n,1e-6)*(t**2).sum())
def job(k):
    ci,t=k; a=col(ci); out=[]
    for flip,tt in ((0,t),(1,t[::-1])):
        b=max((ncc(np.roll(a,s,1),tt) for s in (0,)),key=lambda c:c.max())
        b=np.maximum.reduce([ncc(np.roll(a,s,1),tt) for s in (-3,0,3)])
        m=nd.maximum_filter1d(b,81)
        for i in np.where((b==m)&(b>.3))[0]: out.append((round(float(b[i]),2),ci,round(float(met(i+len(t)-1))),round(float(met(i))),flip))
    return out
if __name__=='__main__':
    ci,y0,y1=map(int,sys.argv[1:4]); a=col(ci); r0,r1=int(row(y1)),int(row(y0)); t=a[r0:r1]
    with Pool(6) as p: R=sorted(sum(p.map(job,[(c,t) for c in range(20)]),[]),reverse=True)
    v=np.array([r[0] for r in R]); print(np.histogram(v,np.arange(.3,1.05,.05)))
    for r in R[:int(sys.argv[4]) if len(sys.argv)>4 else 45]: print(*r)
