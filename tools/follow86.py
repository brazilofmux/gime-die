# Follow nets from seed points in a trace86c npz: list every segment of the net (metal coords) and junctions.
# usage: follow86.py nets.npz x,y [x,y ...]   (half-stitch px of the strip)
import sys, numpy as np
from scipy import ndimage as nd
z=np.load(sys.argv[1]); Hl,Vl,nH,root,pairs=z['Hl'],z['Vl'],int(z['nH']),z['root'],z['pairs']; mx0,my0=z['origin']
Hs=nd.find_objects(Hl); Vs=nd.find_objects(Vl); P=1.26
M=lambda x,y:(round(mx0+x/P),round(my0+y/P))
for s in sys.argv[2:]:
    x,y=map(int,s.split(','))
    w=Vl[y-3:y+4,x-12:x+13]; ids=[nH+int(v) for v in np.unique(w) if v]
    if not ids: w=Hl[y-12:y+13,x-3:x+4]; ids=[int(v) for v in np.unique(w) if v]
    if not ids: print(s,'no wire'); continue
    r=root[ids[0]]; mem=np.nonzero(root==r)[0]
    print(f'seed {s} metal {M(x,y)}: {len(mem)} segments')
    for k in mem:
        if k==0: continue
        if k<=nH: ys,xs=Hs[k-1]; print('  H y=%d x=%d..%d'%(M(0,(ys.start+ys.stop)//2)[1],M(xs.start,0)[0],M(xs.stop,0)[0]))
        else: ys,xs=Vs[k-nH-1]; print('  V x=%d y=%d..%d'%(M((xs.start+xs.stop)//2,0)[0],M(0,ys.start)[1],M(0,ys.stop)[1]))
