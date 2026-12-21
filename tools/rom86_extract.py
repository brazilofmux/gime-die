# Extract the 1986 GIME font ROM bit matrix (64 x 80) from gime86acid1.tif.
# Lattice: 33 contact rows; cells above/below each contact; 48 bit cols left half, 32 right half.
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S=sys.argv[2]
f=sys.argv[1]; im=Image.open(f); W,H=im.size; t=im.tile[0]
A=np.memmap(f,np.uint8,'r',offset=t.offset,shape=(H,W,3))
rowsL=np.load(S+'/rowsL.npy'); colsL=np.load(S+'/colsL.npy'); colsR=np.load(S+'/colsR.npy')
rowsR=rowsL+9
bitL=[k for k in range(2,56) if k not in (6,15,24,33,42,51)]
bitR=[k for k in range(1,37) if k not in (5,14,23,32)]
assert len(bitL)==48 and len(bitR)==32
hx=16
def patches(rows,cols,a,b):
    P=np.zeros((len(rows),len(cols),b-a,2*hx+1,3),np.float32)
    for i,y in enumerate(rows):
        for k,x in enumerate(cols):
            Y,X=int(round(y)),int(round(x)); P[i,k]=A[Y+a:Y+b,X-hx:X+hx+1]
    return P-P.mean(axis=(2,3,4),keepdims=True)
def cluster(P):
    flat=P.reshape(-1,P[0,0].size); flat=flat-flat.mean(0)
    u,s,vt=np.linalg.svd(flat,full_matrices=False); pc=flat@vt[0]
    lab=(pc>np.median(pc)).astype(int)
    for _ in range(15):
        d=flat[lab==1].mean(0)-flat[lab==0].mean(0); sc=flat@d/np.linalg.norm(d)
        mid=(sc[lab==1].mean()+sc[lab==0].mean())/2; lab=(sc>mid).astype(int)
    return (sc-mid).reshape(P.shape[:2])
out={}
for half,rows,cols in (('L',rowsL,colsL[bitL]),('R',rowsR,colsR[bitR])):
    up=cluster(patches(rows[1:],cols,-36,-6))   # rows 1..32 have a cell above
    dn=cluster(patches(rows[:-1],cols,6,36))    # rows 0..31 have a cell below
    # bit row order: row0.dn, row1.up, row1.dn, ..., row31.dn, row32.up
    Z=np.zeros((64,len(cols)))
    Z[0::2]=dn; Z[1::2]=up
    out[half]=(up,dn)
    np.save(S+f'/Z86{half}.npy',Z)
    for nm,z in (('up',up),('dn',dn)):
        print(half,nm,'margin<0.15*spread:',int((abs(z)<0.15*np.std(z)).sum()),'of',z.size)
