# Cell-catalog test on one acid1 logic column: segment at diffusion-free gaps, then group segments by appearance.
import sys, numpy as np, os
from PIL import Image
from scipy import ndimage as nd
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=(os.environ.get('GIME_SCRATCH') or os.path.join(G, 'scratch')) + '/'; os.makedirs(S, exist_ok=True)
c=np.load(S+'col_acid.npy').astype(np.float32)          # acid1 y 2400.., x 10560..
mx=c.max(2); mn=c.min(2); sat=(mx-mn)/(mx+1)
m=nd.binary_opening((mx>140)&(sat<0.2),np.ones((3,3)))
# column core x-range: where diffusion density is high
x0,x1=95,420     # column core (both diffusion halves), from the density profile
print('core x',x0,x1)
prof=m[:,x0:x1].sum(1)
empty=prof<=2
lab,n=nd.label(empty); gaps=[(o[0].start,o[0].stop) for o in nd.find_objects(lab) if o[0].stop-o[0].start>=4]
cuts=[(a+b)//2 for a,b in gaps]
segs=[(cuts[i],cuts[i+1]) for i in range(len(cuts)-1) if cuts[i+1]-cuts[i]>=20]
hs=np.array([b-a for a,b in segs]); print(len(segs),'segments; heights',np.percentile(hs,[0,25,50,75,100]))
np.save(S+'segs.npy',np.array(segs)); np.save(S+'core.npy',np.array([x0,x1]))
# grouping: compare masks of equal height (+-2) allowing vertical/horizontal flips
g=nd.gaussian_filter(m[:,x0:x1].astype(np.float32),1.5)
feats=[g[a:b] for a,b in segs]
def sim(A,B):
    best=0
    for F in (B,B[::-1],B[:,::-1],B[::-1,::-1]):
        h=min(len(A),len(F)); 
        if abs(len(A)-len(F))>3: return 0
        for d in range(-2,3):
            a=A[max(0,d):h+min(0,d)] ; f=F[max(0,-d):h-max(0,d)] if d>0 else F[max(0,-d):h+min(0,d)]
            k=min(len(a),len(f)); a=a[:k]; f=f[:k]
            a2=a-a.mean(); f2=f-f.mean(); v=(a2*f2).sum()/np.sqrt((a2*a2).sum()*(f2*f2).sum()+1e-9)
            best=max(best,v)
    return best
N=len(feats); cl=-np.ones(N,int); reps=[]
for i in range(N):
    for k,r in enumerate(reps):
        if sim(feats[r],feats[i])>0.85: cl[i]=k; break
    else: reps.append(i); cl[i]=len(reps)-1
counts=np.bincount(cl)
print('types',len(reps)); print('instances per type (sorted)',sorted(counts.tolist(),reverse=True))
np.save(S+'cl.npy',cl); np.save(S+'reps.npy',np.array(reps))
