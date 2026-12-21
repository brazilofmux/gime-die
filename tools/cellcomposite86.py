# Mark templates that are tiled by smaller templates (fused neighbours) as composites; the rest form the primitive library.
import os, sys, json, glob, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import ncc_map
from scipy import ndimage as nd
from PIL import Image
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=G + '/cells86/templates'
idx=json.load(open(OUT+'/index.json'))
T={}
for I in idx:
    f=glob.glob(f"{OUT}/T{I['rank']:03d}_type{I['type']}.png")[0]
    g=np.asarray(Image.open(f).convert('L'),np.float32); g=g-nd.gaussian_filter(g,10); T[I['rank']]=g
M=10
res=[]
for I in idx:
    r=I['rank']; A=T[r]; Ha=A.shape[0]-2*M
    covered=np.zeros(Ha,bool); parts=[]
    # try smaller templates, larger first
    for J in sorted(idx,key=lambda J:-J['height']):
        s=J['rank']
        if s==r or J['height']>=I['height']-8 or J['height']<20: continue
        B=T[s][M:-M,10:-10]
        for F in (B,B[::-1]):
            if F.shape[0]>A.shape[0] or F.shape[1]>A.shape[1]: continue
            mp=ncc_map(F,A); prof=mp.max(1)
            for _ in range(3):
                k=int(np.argmax(prof)); v=prof[k]
                if v<0.8: break
                y0=k-M; y1=y0+F.shape[0]
                seg=covered[max(y0,0):max(min(y1,Ha),0)]
                if seg.size and seg.mean()<0.3:
                    covered[max(y0,0):min(y1,Ha)]=True; parts.append((s,round(float(v),2),int(y0)))
                prof[max(0,k-F.shape[0]//2):k+F.shape[0]//2]=-1
    frac=float(covered.mean()); comp=len(parts)>=1 and frac>0.8
    res.append({**I,'composite':comp,'covered':round(frac,2),'parts':parts})
    print(r,I['type'],I['height'],'composite' if comp else 'primitive',round(frac,2),parts[:4],flush=True)
json.dump(res,open(OUT+'/composite.json','w'),indent=1)
print('primitives',sum(not x['composite'] for x in res),'of',len(res))
