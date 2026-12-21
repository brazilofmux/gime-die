# Find bond pads in gime86metal.tif by template matching on a 1/6-scale copy; writes pads list + labelled overview.
import sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tifmap import tifmap
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.signal import fftconvolve
S=sys.argv[1]; st=6
a=tifmap('1986 GIME/gime86metal.tif')
small=np.ascontiguousarray(a[::st,::st]); np.save(S+'/met6.npy',small)
g=small.astype(np.float32).mean(2)
e=np.hypot(nd.sobel(g,0),nd.sobel(g,1))
# template: the pad frame from a clean pad near the top edge, interior masked
H,W=g.shape
print('scaled',W,H)
n=97; T=np.zeros((n+8,n+8),np.float32); T[2:6,2:-2]=1; T[-6:-2,2:-2]=1; T[2:-2,2:6]=1; T[2:-2,-6:-2]=1
T-=T.mean()
c=fftconvolve(e-e.mean(),T[::-1,::-1],mode='same')
border=np.zeros_like(c,bool); m=700; border[:m]=True; border[-m:]=True; border[:,:m]=True; border[:,-m:]=True
c[~border]=0
mx=nd.maximum_filter(c,size=120)
pk=np.argwhere((c==mx)&(c>0))
vals=c[pk[:,0],pk[:,1]]
order=np.argsort(-vals); pk=pk[order]; vals=vals[order]
print('top values',vals[:80].astype(int).tolist())
np.save(S+'/padcand.npy',np.c_[pk,vals])
