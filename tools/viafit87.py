import numpy as np,sys
from scipy.spatial import cKDTree
S=sys.argv[1]; V={n:np.load(f'{S}/v_{n}.npy') for n in ('m1','m8','m9')}
def basis(p): x,y=p[:,0]/12000-1,p[:,1]/12000-1; return np.stack([np.ones_like(x),x,y,x*y,x*x,y*y,x**3,y**3,x*x*y,x*y*y],1)
good={n:v[(v[:,2]>.85)&(v[:,3]>30)] for n,v in V.items()}; ref=cKDTree(good['m1'][:,:2]); M={'m1':V['m1'][:,:2]}
for n in ('m8','m9'):
    g=good[n][:,:2]; C=np.zeros((10,2)); 
    for lim in (28,22,14,9,6,5):
        q=g+basis(g)@C; d,i=ref.query(q); k=d<lim; C=np.linalg.lstsq(basis(g[k]),good['m1'][i[k],:2]-g[k],rcond=None)[0]
    q=g+basis(g)@C; d,_=ref.query(q); print(n,'good vias',len(g),'median miss',np.median(d[d<9]).round(2),'within 5 px',(d<5).mean().round(4)); np.save(f'{S}/fit_{n}.npy',C); M[n]=V[n][:,:2]+basis(V[n][:,:2])@C
P=np.concatenate([M[n] for n in M]); W=np.concatenate([np.full(len(M[n]),i) for i,n in enumerate(M)]); Z=np.concatenate([V[n][:,2:] for n in M])
o=np.argsort(-Z[:,0]); T=cKDTree(P); used=np.zeros(len(P),bool); R=[]
for k in o:
    if used[k] or Z[k,0]<.7: continue
    s=[0,0,0]; c=[-99,-99,-99]
    for j in T.query_ball_point(P[k],8):
        if not used[j] and Z[j,0]>s[W[j]]: s[W[j]]=Z[j,0]; c[W[j]]=Z[j,1]
        used[j]=True
    R.append((*P[k],*s,*c))
R=np.array(R); np.save(S+'/vias87.npy',R); yes=(R[:,2:5]>.72)&(R[:,5:8]>12); n=yes.sum(1); print('candidates',len(R),'votes 0..3',np.bincount(n,minlength=4))
print('per chip yes',yes.sum(0))
