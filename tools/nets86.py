# Extract routing nets from the half-scale metal image: horizontal (top metal) and vertical (lower metal) wires joined at vias.
import sys, numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
S=sys.argv[1]
g=np.load(S+'/g2.npy')
m=g>150
h=nd.binary_opening(m,structure=np.ones((1,31),bool))
vm=nd.binary_closing(m,structure=np.ones((9,1),bool))          # bridge the top-metal edges that cut lower-metal wires at crossings
v=nd.binary_opening(vm,structure=np.ones((31,1),bool))
hl,nh=nd.label(h); vl,nv=nd.label(v)
print('h comps',nh,'v comps',nv)
np.save(S+'/hl.npy',hl.astype(np.int32)); np.save(S+'/vl.npy',vl.astype(np.int32))
# vias: template from a known via
ty,tx=4333,8601
w=g[ty-12:ty+13,tx-12:tx+13].astype(np.float32)
yy,xx=np.unravel_index(np.argmin(nd.uniform_filter(w,3)),w.shape)
print('template local dark min at',yy,xx)
np.save(S+'/viatmpl.npy',w)
