# Average of the three 1987 metal pictures in gime87metal.jpg coordinates. usage: avg87.py dir y0 y1  (one band; run bands in parallel)
import numpy as np,sys; from scipy import ndimage as nd
S=sys.argv[1]; y0,y1=int(sys.argv[2]),int(sys.argv[3]); A={q:np.load(f'{S}/{q}.npy',mmap_mode='r') for q in ('m1','m8','m9')}
C={q:np.load(f'{S}/fit_{q}.npy') for q in ('m8','m9')}; H,W=A['m1'].shape; O=np.lib.format.open_memmap(S+'/avg87.npy',mode='r+')
def basis(x,y): u,v=x/12000-1,y/12000-1; return np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,u**3,v**3,u*u*v,u*v*v],-1)
# brightness: each picture is divided by its own metal level (95th percentile of 1000 px blocks, smoothed), so bare chip and metal keep the same values everywhere
def level(a):
    n=1000; g=np.array([[np.percentile(a[j:j+n:7,i:i+n:7],95) for i in range(0,a.shape[1],n)] for j in range(0,a.shape[0],n)]); return nd.gaussian_filter(nd.median_filter(g,3),1)
L={q:level(a) for q,a in A.items()}
def norm(b,q,x,y): h,w=b.shape; return b/nd.map_coordinates(L[q],[np.full(1,(y+h/2)/1000-.5),np.full(1,(x+w/2)/1000-.5)],order=1,mode='nearest')[0]
for y in range(y0,y1,250):
    for x in range(0,W,250):
        h,w=min(250,H-y,y1-y),min(250,W-x); a=[norm(np.array(A['m1'][y:y+h,x:x+w],dtype='f4'),'m1',x,y)]
        for q in C:
            gy,gx=np.mgrid[y:y+h:1,x:x+w:1].astype('f8'); d=basis(np.array([x+w/2.]),np.array([y+h/2.]))@C[q]; dx,dy=d[0]   # shift is constant to <0.5 px over a 250 px tile
            sx,sy=x-dx,y-dy; ix,iy=int(np.floor(sx)),int(np.floor(sy))
            yy=np.clip(np.arange(iy,iy+h+1),0,A[q].shape[0]-1); xx=np.clip(np.arange(ix,ix+w+1),0,A[q].shape[1]-1)
            b=np.array(A[q][yy[0]:yy[-1]+1,xx[0]:xx[-1]+1],dtype='f4'); b=b[np.ix_(yy-yy[0],xx-xx[0])]; fx,fy=sx-ix,sy-iy
            a.append(norm((b[:-1,:-1]*(1-fx)+b[:-1,1:]*fx)*(1-fy)+(b[1:,:-1]*(1-fx)+b[1:,1:]*fx)*fy,q,x,y))
        O[y:y+h,x:x+w]=np.clip(np.median(a,0)*210,0,255)
