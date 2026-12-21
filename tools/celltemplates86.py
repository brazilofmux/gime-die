# Average aligned instances of each cell type into a clean template image (acid1 colour), for the top-N types by area.
import os, sys, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cellsim import ncc_map
from scipy import ndimage as nd
from PIL import Image, ImageDraw
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'; N=int(sys.argv[1]) if len(sys.argv)>1 else 36
d=json.load(open(f'{OUT}/types_cells2.json')); cl=np.array(d['cl'])
P=json.load(open(f'{OUT}/cells2.json')); H=np.array([b-a for _,a,b in P]); cnt=np.bincount(cl)
area=np.bincount(cl,weights=H); order=np.argsort(-area)[:N]
cols={ci:np.load(f'{OUT}/col{ci:02d}.npy',mmap_mode='r') for ci in range(20)}
M=10
def grab(i):
    ci,a,b=P[i]; return np.asarray(cols[ci][max(a-2300-M,0):b-2300+M, 270-200:270+200]).astype(np.float32)
def hp(x): g=x.mean(2); return g-nd.gaussian_filter(g,10)
os.makedirs(f'{OUT}/templates',exist_ok=True); info=[]
for rank,t in enumerate(order):
    idx=np.nonzero(cl==t)[0]; hh=H[idx]; ref_i=idx[np.argsort(hh)[len(hh)//2]]; ref=grab(ref_i); R=hp(ref)
    acc=np.zeros_like(ref); n=0
    for i in idx[:60]:
        s=grab(i); best=None
        for f in range(4):
            S=s[::-1] if f in (1,3) else s; S=S[:,::-1] if f in (2,3) else S
            # align S onto ref: search shifts by correlating ref interior inside S
            Ri=R[M:-M,10:-10] if R.shape[0]>2*M+8 else R
            if S.shape[0]<Ri.shape[0] or S.shape[1]<Ri.shape[1]: continue
            mp=ncc_map(Ri,hp(S)); k=np.unravel_index(np.argmax(mp),mp.shape); v=mp[k]
            if best is None or v>best[0]: best=(v,S,k)
        if best is None or best[0]<0.55: continue
        v,S,(ky,kx)=best; dy=ky-M; dx=kx-10
        Sh=nd.shift(S,(-dy,-dx,0),order=1,mode='nearest')
        h=min(Sh.shape[0],acc.shape[0]); acc[:h]+=Sh[:h]; n+=1
    avg=(acc/max(n,1)).clip(0,255).astype(np.uint8)
    Image.fromarray(avg).save(f'{OUT}/templates/T{rank:03d}_type{t}.png')
    info.append({'rank':rank,'type':int(t),'instances':int(cnt[t]),'averaged':n,'height':int(np.median(hh))})
    print(rank,t,cnt[t],n,int(np.median(hh)),flush=True)
json.dump(info,open(f'{OUT}/templates/index.json','w'),indent=1)
