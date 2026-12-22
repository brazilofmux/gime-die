# viajoint86.py x,y0,y1 ...: two via pads about one track pitch apart on one vertical track: one wire, or two wires end to end?
# Give the pads' centres as read off an enlarged photo (tiles86/g2.npy, metal px). Prints brightness across the track in the gap.
# Two wires: bare chip (about 85+) crosses the whole track, no dark flanks. One wire: dark wire edges (under about 45) on both sides.
# With no arguments prints five pairs that other evidence had already shown to be two wires.
import sys,numpy as np
from scipy import ndimage as nd
g=np.load('tiles86/g2.npy',mmap_mode='r')
K=[(12683,10487,10522),(20366,17100,17135),(20484,17521,17555),(20838,18323,18358),(16983,14929,14965)]
D=np.arange(-24,25,4); print('offset from track centre  ',*[f'{d:4d}' for d in D])
for x,a,b in [tuple(map(int,q.split(','))) for q in sys.argv[1:]] or K:
    m=(a+b)/2; rows=[nd.map_coordinates(np.asarray(g[a//2-20:b//2+20,x//2-30:x//2+30],float),[np.full(len(D),(m+o)/2-(a//2-20)),(x+D)/2-(x//2-30)],order=1) for o in(-3,0,3)]
    print(f'{x},{a},{b}'.ljust(26),*[f'{v:4.0f}' for v in np.max(rows,0)])
