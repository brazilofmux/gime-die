# Split fused chunks (one-off types) by template-matching recurring types inside them.
import os, sys, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import desc, ncc_map
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'
d=json.load(open(f'{OUT}/types_cells.json')); cl=np.array(d['cl']); cnt=np.bincount(cl)
P=json.load(open(f'{OUT}/cells.json')); H=np.array([b-a for _,a,b in P])
cols={ci:np.load(f'{OUT}/col{ci:02d}.npy',mmap_mode='r') for ci in range(20)}
masks={ci:np.unpackbits(np.load(f'{OUT}/mask{ci:02d}.npy'),axis=1)[:,:540].astype(bool) for ci in range(20)}
# templates: one representative (median-height instance) per recurring type with height>=20
tmpl=[]
for t in np.nonzero(cnt>=2)[0]:
    idx=np.nonzero(cl==t)[0]; hh=H[idx]
    if np.median(hh)<20: continue
    i=idx[np.argsort(hh)[len(hh)//2]]; ci,a,b=P[i]
    D=desc(np.asarray(cols[ci]),a,b); m=6; T=D[m:-m,m:-m]
    for f,F in enumerate((lambda x:x, lambda x:x[::-1])):
        tmpl.append((int(t),f,F(T),b-a))
print(len(tmpl),'templates',flush=True)
new=[]; nsplit=0
for i in range(len(P)):
    if cnt[cl[i]]>1: new.append(P[i]); continue
    ci,a,b=P[i]; D=desc(np.asarray(cols[ci]),a,b)   # half-res, margin 6 (=12 px) around the chunk
    cands=[]
    for t,f,T,h in tmpl:
        if T.shape[0]>D.shape[0] or T.shape[1]>D.shape[1]: continue
        r=ncc_map(T,D).max(1)                     # best over x for each y
        for _ in range(4):
            k=int(np.argmax(r)); v=r[k]
            if v<0.75: break
            y=a-12+2*k+12                          # top of match in acid coords
            cands.append((v,y,y+h,t))
            r[max(0,k-h//4):k+h//4+1]=-1
    cands.sort(key=lambda c:-(c[0]*(c[2]-c[1])))
    placed=[]
    for v,y0,y1,t in cands:
        if all(y1<=p0+4 or y0>=p1-4 for p0,p1,_ in placed): placed.append((y0,y1,t))
    if not placed: new.append(P[i]); continue
    nsplit+=1; placed.sort()
    # residual intervals become their own candidate cells (trimmed to diffusion)
    edges=[a]+[x for p in placed for x in p[:2]]+[b]
    core=masks[ci][:,270-175:270+175].sum(1)
    for p0,p1,_ in placed: new.append([ci,max(a,p0),min(b,p1)])
    for k in range(0,len(edges),2):
        s,e=edges[k],edges[k+1]
        if e-s<10: continue
        rr=np.nonzero(core[s-2300:e-2300]>2)[0]
        if len(rr)>=8: new.append([ci,s+int(rr[0]),s+int(rr[-1])+1])
new.sort(); print('split',nsplit,'chunks; cells now',len(new))
json.dump(new,open(f'{OUT}/cells2.json','w'))
