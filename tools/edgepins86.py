# Statistical edge-pin map for a cell type from metal alone: track ends that run inward from a cell's side edge (|dx| 140-186),
# in cell coordinates (flip-corrected), counted per copy in 17-px bins. usage: edgepins86.py TYPE [null]

import numpy as np, json, sys, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import followx86 as F
W,H=28708,24298; G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cols=json.load(open(G+'/tools/cols86_acid1.json')); fit=json.load(open(G+'/tools/acid86_to_metal.json'))
cells=json.load(open(G+'/cells86/cells2.json')); tc=json.load(open(G+'/cells86/types_cells2.json'))
LOCAL={3:(16,-13),4:(-22,-13)}
def colc(ci,my):
    cm=W-1-cols[ci][0]; return cm+fit['dx'][0]*cm+fit['dx'][1]*my+fit['dx'][2]+LOCAL.get(ci,(0,0))[0]
ends=[]
for n,s in F.S.items():
    for sl in s['Hs']:
        if sl is None: continue
        y=s['oy']+(sl[0].start+sl[0].stop)/2/s['PH']
        ends+= [(s['ox']+sl[1].start/s['PH'],y,'start'),(s['ox']+sl[1].stop/s['PH'],y,'stop')]
E=np.array([(e,y) for e,y,_ in ends]); SIDE=np.array([s for *_,s in ends])
T=int(sys.argv[1]); rows=[]
for i,(ci,a,b) in enumerate(cells):
    if tc['cl'][i]!=T: continue
    ly=LOCAL.get(ci,(0,0))[1]; my0=H-1-b+ly+fit['dy'][2]; my1=H-1-a+ly+fit['dy'][2]; cm=colc(ci,(my0+my1)/2)
    if not(15450<cm-200 and cm+200<23350 and 7250<my0 and my1<21950): continue
    f=tc['flip'][i]; vflip=f in (1,3); hflip=f in (2,3)
    m=(E[:,1]>=my0)&(E[:,1]<=my1)&(np.abs(E[:,0]-cm)>=140)&(np.abs(E[:,0]-cm)<=186)
    for (x,y),sd in zip(E[m],SIDE[m]):
        dx=x-cm
        if not((dx<0 and sd=='start') or (dx>0 and sd=='stop')): continue
        yo=(y-my0) if not vflip else (my1-y); side='L' if dx<0 else 'R'; side=side if not hflip else ('R' if side=='L' else 'L')
        rows.append((i,side,round(yo),round(my1-my0)))
inst=sorted({r[0] for r in rows}); hgt=np.median([r[3] for r in rows]) if rows else 0
print(f'type {T}: {len(inst)} copies, cell height ~{hgt:.0f}')
import collections
for side in 'LR':
    cnt=collections.defaultdict(set)
    for i,s,yo,_ in rows:
        if s==side: cnt[yo//17].add(i)
    print(f'  side {side}:',[f'{b*17}-{b*17+17}:{len(v)}' for b,v in sorted(cnt.items()) if len(v)>=max(2,len(inst)//3)])
json.dump(rows,open(f'{G}/cells86/pinmaps/t{T}_edge_ends.json','w'))

if len(sys.argv)>2 and sys.argv[2]=='null':
    rng=np.random.default_rng(3)
    real=[(cells[i][0]) for i in inst]
    # windows: same columns as the real copies, random y inside the stitched band, same height, random vflip
    mx_=[];out=[]
    for rep in range(300):
        rows=[]
        for k in range(len(inst)):
            ci=real[k]; my0=rng.uniform(7300,21900-hgt); my1=my0+hgt; cm=colc(ci,(my0+my1)/2); vflip=rng.random()<0.5
            m=(E[:,1]>=my0)&(E[:,1]<=my1)&(np.abs(E[:,0]-cm)>=140)&(np.abs(E[:,0]-cm)<=186)
            for (x,y),sd in zip(E[m],SIDE[m]):
                dx=x-cm
                if not((dx<0 and sd=='start') or (dx>0 and sd=='stop')): continue
                yo=(y-my0) if not vflip else (my1-y); rows.append((k,'L' if dx<0 else 'R',int(yo)))
        best=0
        for side in 'LR':
            cnt=collections.defaultdict(set)
            for k,s,yo in rows:
                if s==side: cnt[yo//17].add(k)
            best=max([best]+[len(v) for v in cnt.values()])
        mx_.append(best)
    mx_=np.array(mx_)
    print('null: max copies in any bin, 300 random sets:', {v:int((mx_==v).sum()) for v in sorted(set(mx_))})
    print('P(null max >= 10) =',(mx_>=10).mean(),' P(>=8) =',(mx_>=8).mean())
