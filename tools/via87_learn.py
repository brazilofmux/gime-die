# Learn a set of via templates (one per shape: which sides the wires leave on) from the averaged 1987 picture.
# usage: via87_learn.py dir start.npy   start = N x 2 array of vias to begin from -> tools/via87_templates.npy
import numpy as np,sys
S=sys.argv[1]; a=np.load(S+'/avg87.npy',mmap_mode='r'); R=15; yy,xx=np.mgrid[-R:R+1,-R:R+1]; m=np.hypot(yy,xx)<=13
p=np.load(sys.argv[2]).astype(int); X=[]
for x,y in p:
    best=None
    for dy in range(-2,3):
        for dx in range(-2,3):
            w=np.array(a[y+dy-R:y+dy+R+1,x+dx-R:x+dx+R+1],dtype='f4')
            if w.shape!=m.shape: continue
            s=w[R-2:R+3,R-2:R+3].mean()                                   # centre each patch on its hole
            if best is None or s<best[0]: best=(s,w)
    if best: v=best[1][m]; v=v-v.mean(); X.append(v/np.linalg.norm(v))
X=np.array(X)
# only patches with a closed ring: every one of 8 ring sectors brighter than the hole
rr=np.hypot(yy,xx); th=np.floor((np.arctan2(yy,xx)+np.pi)/(np.pi/4)+.5)%8; F=np.zeros((len(X),)+m.shape,'f4'); F[:,m]=X
closed=lambda F: np.min([F[:,(rr>=5)&(rr<8)&(th==k)].mean(1) for k in range(8)],0)-F[:,rr<2.6].mean(1)
q=closed(F); print('closed ring',(q>.012).sum(),'of',len(q)); X=X[q>.012]; rng=np.random.default_rng(0); K=12; C=X[rng.choice(len(X),K,replace=False)]
for it in range(40):
    l=(X@C.T).argmax(1); C=np.array([X[l==k].mean(0) if (l==k).sum()>3 else X[rng.integers(len(X))] for k in range(K)]); C/=np.linalg.norm(C,axis=1)[:,None]
s=(X@C.T).max(1); print(len(X),'per shape',np.bincount(l,minlength=K),'own match 5/50%',np.percentile(s,(5,50)).round(2)); T=np.zeros((K,2*R+1,2*R+1),'f4'); T[:,m]=C; q=closed(T); print('ring of each shape',q.round(3)); np.save('tools/via87_templates.npy',T)
