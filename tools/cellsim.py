# Similarity between two acid1 pieces: best normalized cross-correlation over flips and a +-12 px 2D shift.
import numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
HALF=270; M=12
def desc(colarr, a, b, y0=2300):
    s=colarr[max(a-y0-M,0):b-y0+M, HALF-190-M:HALF+190+M].astype(np.float32).mean(2)
    s=s-nd.gaussian_filter(s,12)
    return nd.zoom(s,0.5,order=1)        # half res
def ncc_map(T,I):
    T=T-T.mean(); n=T.size; T/= (np.sqrt((T*T).sum())+1e-9)
    num=fftconvolve(I,T[::-1,::-1],mode='valid')
    s1=fftconvolve(I,np.ones_like(T),mode='valid'); s2=fftconvolve(I*I,np.ones_like(T),mode='valid')
    den=np.sqrt(np.maximum(s2-s1*s1/n,1e-9))
    return num/den
def sim(DA,DB):
    m=M//2   # margin at half res
    T=DA[m:-m, m:-m] if DA.shape[0]>2*m+4 else DA
    best=(-1,0)
    for f,F in enumerate((lambda x:x, lambda x:x[::-1], lambda x:x[:,::-1], lambda x:x[::-1,::-1])):
        I=F(DB)
        if I.shape[0]<T.shape[0] or I.shape[1]<T.shape[1]: continue
        v=ncc_map(T,I).max()
        if v>best[0]: best=(float(v),f)
    return best
