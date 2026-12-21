# Strict clustering of gap-delimited pieces (acid1). Same type = NCC>THR after best flip and small shift, equal height +-3.
import os, json, numpy as np
from scipy import ndimage as nd
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'; HALF=270; THR=float(os.environ.get('THR','0.9'))
pieces=json.load(open(OUT+'/pieces.json'))
colsj=json.load(open(G+'/tools/cols86_acid1.json'))
cols={}; 
def col(ci):
    if ci not in cols: cols[ci]=np.load(f'{OUT}/col{ci:02d}.npy')
    return cols[ci]
y0s={ci:(2300) for ci in range(20)}
D=[]
for ci,a,b in pieces:
    s=col(ci)[a-2300-4:b-2300+4, HALF-190:HALF+190].astype(np.float32)
    L=s.mean(2); L=L-nd.gaussian_filter(L,12); L=nd.zoom(L,1/3,order=1)
    D.append(L)
def ncc(A,B):
    h=min(A.shape[0],B.shape[0]); w=min(A.shape[1],B.shape[1]); best=-1
    for dy in (-1,0,1):
        for dx in range(-3,4):
            a=A[max(dy,0):h+min(dy,0), 3+dx:w-3+dx]; b=B[max(-dy,0):h-max(dy,0) if dy>0 else h+min(dy,0)-0, 3:w-3]
            k=min(len(a),len(b)); a=a[:k]; b=b[:k]
            a=a-a.mean(); b=b-b.mean(); v=(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9)
            best=max(best,v)
    return best
FL=[lambda x:x, lambda x:x[::-1], lambda x:x[:,::-1], lambda x:x[::-1,::-1]]
H=np.array([b-a for _,a,b in pieces])
order=np.argsort(-H)
reps=[]; cl=-np.ones(len(pieces),int); flip=np.zeros(len(pieces),int); score=np.zeros(len(pieces))
for i in order:
    best=(0,-1,0)
    for k,r in enumerate(reps):
        if abs(H[r]-H[i])>3: continue
        for f,F in enumerate(FL):
            v=ncc(D[r],F(D[i]))
            if v>best[0]: best=(v,k,f)
    if best[0]>THR: cl[i]=best[1]; flip[i]=best[2]; score[i]=best[0]
    else: reps.append(i); cl[i]=len(reps)-1
cnt=np.bincount(cl)
print('pieces',len(pieces),'types',len(reps))
print('types with >=2 instances',int((cnt>=2).sum()),'covering',int(cnt[cnt>=2].sum()),'pieces')
print('top counts',sorted(cnt.tolist(),reverse=True)[:40])
json.dump({'cl':cl.tolist(),'flip':flip.tolist(),'reps':[int(r) for r in reps],'score':score.tolist()},open(OUT+f'/clusters_{THR}.json','w'))
