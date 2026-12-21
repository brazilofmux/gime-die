# Compare cluster representatives (clusters with >=2 members) to find duplicate types (over-splitting).
import os, sys, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import desc, sim
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'
d=json.load(open(OUT+'/clustersB_0.7.json')); cl=np.array(d['cl']); reps=d['reps']
P=json.load(open(OUT+'/pieces.json')); cnt=np.bincount(cl); H=np.array([b-a for _,a,b in P])
cols={ci:np.load(f'{OUT}/col{ci:02d}.npy',mmap_mode='r') for ci in range(20)}
big=[k for k in range(len(reps)) if cnt[k]>=2]
D={k:desc(np.asarray(cols[P[reps[k]][0]]),P[reps[k]][1],P[reps[k]][2]) for k in big}
pairs=[]
for x,k in enumerate(big):
    for j in big[x+1:]:
        if abs(H[reps[k]]-H[reps[j]])>16: continue
        A,B=(D[k],D[j]) if D[k].shape[0]<=D[j].shape[0] else (D[j],D[k])
        v,f=sim(A,B)
        if v>0.55: pairs.append((round(v,3),k,j,int(cnt[k]),int(cnt[j]),int(H[reps[k]]),int(H[reps[j]])))
pairs.sort(reverse=True); print(len(big),'types compared;',len(pairs),'pairs >0.55')
for p in pairs[:40]: print(p)
json.dump(pairs,open(OUT+'/merge_pairs.json','w'))
