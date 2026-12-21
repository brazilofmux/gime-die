# Merge duplicate cell types: union types whose representatives match with NCC > MT and heights within 6 px.
import os, sys, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import desc, sim
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'; MT=float(os.environ.get('MT','0.8')); SRC=os.environ.get('SRC','cells')
d=json.load(open(f'{OUT}/clusters_{SRC}_0.7.json')); cl=np.array(d['cl']); reps=d['reps']
P=json.load(open(f'{OUT}/{SRC}.json')); H=np.array([b-a for _,a,b in P]); cnt=np.bincount(cl,minlength=len(reps))
cols={ci:np.load(f'{OUT}/col{ci:02d}.npy',mmap_mode='r') for ci in range(20)}
D=[desc(np.asarray(cols[P[r][0]]),P[r][1],P[r][2]) for r in reps]
par=list(range(len(reps)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
n=0
for k in range(len(reps)):
    for j in range(k+1,len(reps)):
        if abs(H[reps[k]]-H[reps[j]])>6: continue
        A,B=(D[k],D[j]) if D[k].shape[0]<=D[j].shape[0] else (D[j],D[k])
        v,_=sim(A,B)
        if v>MT and f(k)!=f(j): par[f(j)]=f(k); n+=1
root=np.array([f(k) for k in range(len(reps))]); uniq={r:i for i,r in enumerate(sorted(set(root)))}
newcl=np.array([uniq[root[c]] for c in cl]); c2=np.bincount(newcl)
print('merged',n,'pairs ->',len(uniq),'types; recurring',int((c2>=2).sum()),'covering',f'{c2[c2>=2].sum()/len(cl):.0%}','of cells')
print('top',sorted(c2.tolist(),reverse=True)[:30])
json.dump({'cl':newcl.tolist(),'flip':d['flip']},open(f'{OUT}/types_{SRC}.json','w'))
