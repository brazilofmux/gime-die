# Read the 64x80 cells from a registered image (T.npy + Toff.npy from rom86_register.py), same lattice as acid1.
import sys, numpy as np
S=sys.argv[1]; out=sys.argv[2]
T=np.load(S+'/T.npy'); dy,dx=np.load(S+'/Toff.npy')
rowsL=np.load(S+'/rowsL.npy')+dy; colsL=np.load(S+'/colsL.npy')+dx; colsR=np.load(S+'/colsR.npy')+dx
rowsR=rowsL+9
bitL=[k for k in range(2,56) if k not in (6,15,24,33,42,51)]
bitR=[k for k in range(1,37) if k not in (5,14,23,32)]
hx=16
def patches(rows,cols,a,b):
    P=np.zeros((len(rows),len(cols),b-a,2*hx+1,3),np.float32)
    for i,y in enumerate(rows):
        for k,x in enumerate(cols):
            Y,X=int(round(y)),int(round(x)); P[i,k]=T[Y+a:Y+b,X-hx:X+hx+1]
    return P-P.mean(axis=(2,3,4),keepdims=True)
B86=np.unpackbits(np.frombuffer(open('rom/gime86raw.bin','rb').read(),np.uint8)).reshape(64,80)
def cluster(P,ref):
    flat=P.reshape(-1,P[0,0].size); flat=flat-flat.mean(0)
    lab=ref.reshape(-1).astype(int)          # start from the acid1 reading
    for _ in range(15):
        d=flat[lab==1].mean(0)-flat[lab==0].mean(0); sc=flat@d/np.linalg.norm(d)
        mid=(sc[lab==1].mean()+sc[lab==0].mean())/2; lab=(sc>mid).astype(int)
    z=(sc-mid)/np.std(sc-mid); return lab.reshape(P.shape[:2]), z.reshape(P.shape[:2])
B=np.zeros((64,80),np.uint8); Z=np.zeros((64,80))
for (c0,c1,rows,cols) in ((0,48,rowsL,colsL[bitL]),(48,80,rowsR,colsR[bitR])):
    B[1::2,c0:c1],Z[1::2,c0:c1]=cluster(patches(rows[1:],cols,-36,-6),B86[1::2,c0:c1])
    B[0::2,c0:c1],Z[0::2,c0:c1]=cluster(patches(rows[:-1],cols,6,36),B86[0::2,c0:c1])
open(out,'wb').write(np.packbits(B.reshape(-1)).tobytes()); np.save(out+'.z.npy',Z)
R87=np.unpackbits(np.frombuffer(open('rom/gimeraw.bin','rb').read(),np.uint8)).reshape(64,80)
print('vs acid1 reading: differ',int((B!=B86).sum()),' vs 1987: differ',int((B!=R87).sum()),
      ' (this=1,87=0:',int(((B==1)&(R87==0)).sum()),' this=0,87=1:',int(((B==0)&(R87==1)).sum()),')')
print('cells with |z|<0.3:',int((abs(Z)<0.3).sum()))
for r,c in np.argwhere(B!=R87): print('  r%d c%d this=%d acid1=%d 87=%d z=%.2f'%(r,c,B[r,c],B86[r,c],R87[r,c],Z[r,c]))
