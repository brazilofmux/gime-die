# Does the acid1 logic column contain repeated cells? For sample windows, find the best match elsewhere (with flips).
import numpy as np, os
from scipy import ndimage as nd
from scipy.signal import fftconvolve
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=(os.environ.get('GIME_SCRATCH') or os.path.join(G, 'scratch')) + '/'; os.makedirs(S, exist_ok=True)
c=np.load(S+'col_acid.npy').astype(np.float32)
mx=c.max(2); mn=c.min(2); sat=(mx-mn)/(mx+1)
m=nd.binary_opening((mx>140)&(sat<0.2),np.ones((3,3))).astype(np.float32)
x0,x1=95,420
col=nd.gaussian_filter(m[:,x0-15:x1+15],1.5)        # allow +-15 px horizontal slack
def match_all(win):
    h,w=win.shape; out=[]
    for name,W in (('id',win),('vflip',win[::-1]),('hflip',win[:,::-1]),('both',win[::-1,::-1])):
        Wz=(W-W.mean())/ (W.std()+1e-6)
        num=fftconvolve(col,Wz[::-1,::-1],mode='valid')
        s1=fftconvolve(col,np.ones_like(W),mode='valid'); s2=fftconvolve(col*col,np.ones_like(W),mode='valid')
        var=np.maximum(s2-s1*s1/W.size,1e-6)
        ncc=num/np.sqrt(var*W.size)
        out.append((name,ncc.max(1)))
    return out
H=120; res=[]
for y in range(200,c.shape[0]-200,150):
    win=nd.gaussian_filter(m[y:y+H,x0:x1],1.5)
    if win.std()<0.15: continue
    best=None
    for name,prof in match_all(win):
        p=prof.copy(); p[max(0,y-60):y+60]=-1          # exclude itself
        k=int(np.argmax(p)); 
        if best is None or p[k]>best[0]: best=(round(float(p[k]),3),k,name)
    res.append((y,)+best)
v=np.array([r[1] for r in res])
print(len(res),'windows; best-match NCC percentiles',np.round(np.percentile(v,[10,25,50,75,90]),3))
print('fraction with a repeat >0.9:',round(float((v>0.9).mean()),2),' >0.8:',round(float((v>0.8).mean()),2))
for r in res[:25]: print(r)
