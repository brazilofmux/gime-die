# Greedy clustering of acid1 pieces with cellsim (2D-shift NCC, flips). Same type: score > THR and height within +-8 px.
import os, sys, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import desc, sim
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'; THR=float(os.environ.get('THR','0.7'))
P=json.load(open(OUT+'/'+os.environ.get('SRC','pieces')+'.json'))
cols={ci:np.load(f'{OUT}/col{ci:02d}.npy') for ci in range(20)}
D=[desc(cols[ci],a,b) for ci,a,b in P]
H=np.array([b-a for _,a,b in P]); order=np.argsort(-H)
reps=[]; cl=-np.ones(len(P),int); fl=np.zeros(len(P),int); sc=np.zeros(len(P))
for n,i in enumerate(order):
    best=(0,-1,0)
    for k,r in enumerate(reps):
        if abs(H[r]-H[i])>4: continue
        v,f=sim(D[i],D[r]) if D[i].shape[0]<=D[r].shape[0] else sim(D[r],D[i])
        if v>best[0]: best=(v,k,f)
        if v>0.9: break
    if best[0]>THR: cl[i]=best[1]; fl[i]=best[2]; sc[i]=best[0]
    else: reps.append(int(i)); cl[i]=len(reps)-1
    if n%300==0: print(n,'pieces,',len(reps),'types',flush=True)
cnt=np.bincount(cl)
print('pieces',len(P),'types',len(reps),'| types with >=2:',int((cnt>=2).sum()),'covering',int(cnt[cnt>=2].sum()))
print('top counts',sorted(cnt.tolist(),reverse=True)[:40])
json.dump({'cl':cl.tolist(),'flip':fl.tolist(),'reps':reps,'score':sc.tolist()},open(OUT+f'/clusters_'+os.environ.get('SRC','pieces')+f'_{THR}.json','w'))
