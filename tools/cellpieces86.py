# Extract the 20 acid1 logic columns, split each into gap-delimited diffusion pieces, and cluster pieces strictly.
import sys, os, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tifmap import tifmap
from scipy import ndimage as nd
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=G+'/cells86'; os.makedirs(OUT,exist_ok=True)
a=tifmap(G+'/1986 GIME/gime86acid1.tif')
cols=json.load(open(G+'/tools/cols86_acid1.json'))
HALF=270
pieces=[]   # (col, y0, y1)
for ci,(cx,_,_) in enumerate(cols):
    y0,y1=(2300,15500) if ci<9 else (2300,21400)
    s=np.asarray(a[y0:y1,cx-HALF:cx+HALF])
    np.save(f'{OUT}/col{ci:02d}.npy',s)
    f=s.astype(np.float32); mx=f.max(2); mn=f.min(2)
    m=nd.binary_opening((mx>140)&((mx-mn)/(mx+1)<0.2),np.ones((3,3)))
    np.save(f'{OUT}/mask{ci:02d}.npy',np.packbits(m,axis=1))
    core=m[:,HALF-175:HALF+175]
    empty=core.sum(1)<=2
    lab,n=nd.label(empty)
    gaps=[(o[0].start,o[0].stop) for o in nd.find_objects(lab) if o[0].stop-o[0].start>=4]
    cuts=[(p+q)//2 for p,q in gaps]
    for i in range(len(cuts)-1):
        if cuts[i+1]-cuts[i]>=15 and core[cuts[i]:cuts[i+1]].sum()>200:
            pieces.append((ci,y0+cuts[i],y0+cuts[i+1]))
    print('col',ci,'x',cx,'pieces so far',len(pieces),flush=True)
json.dump(pieces,open(OUT+'/pieces.json','w'))
