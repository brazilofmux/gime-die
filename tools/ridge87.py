# Wire centre lines of the averaged 1987 metal picture. usage: ridge87.py dir y0 y1   (bands in parallel) -> dir/rv87.npy, rh87.npy (bool maps)
import numpy as np,sys; from scipy import ndimage as nd
S=sys.argv[1]; Y0,Y1=int(sys.argv[2]),int(sys.argv[3]); A=np.load(S+'/avg87.npy',mmap_mode='r'); H,W=A.shape
OV=np.load(S+'/rv87.npy',mmap_mode='r+'); OH=np.load(S+'/rh87.npy',mmap_mode='r+'); PAD=60
def resp(g,ax,core=11,off=13,fw=5,sm=13):
    c=nd.uniform_filter1d(g,core,axis=ax); f=nd.uniform_filter1d(g,fw,axis=ax); lo=np.roll(f,off,ax); hi=np.roll(f,-off,ax)
    r=c-np.maximum(lo,hi); return nd.uniform_filter1d(r,sm,axis=1-ax)
for y in range(Y0,Y1,1500):
    for x in range(0,W,2000):
        a,b=max(y-PAD,0),min(y+1500+PAD,H); c,d=max(x-PAD,0),min(x+2000+PAD,W); g=np.array(A[a:b,c:d],dtype='f4')
        ye,xe=min(y+1500,Y1),min(x+2000,W); s=(slice(y-a,ye-a),slice(x-c,xe-c))
        for ax,O in ((1,OV),(0,OH)):
            r=resp(g,ax); p=(r>=nd.maximum_filter1d(r,15,axis=ax))&(r>22)
            p&=nd.maximum_filter1d(nd.uniform_filter(g,5),13 if ax==1 else 23,axis=1-ax)>165      # bare chip between two wires is grey (about 130), metal is bright
            O[y:ye,x:xe]=p[s]
