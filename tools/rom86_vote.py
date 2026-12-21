# Supervised re-read of a registered image: train on cells where acid1 and 1987 agree, score every cell.
import sys, numpy as np
S=sys.argv[1]; tag=sys.argv[2]
T=np.load(S+'/T.npy'); dy,dx=np.load(S+'/Toff.npy')
rowsL=np.load(S+'/rowsL.npy')+dy; colsL=np.load(S+'/colsL.npy')+dx; colsR=np.load(S+'/colsR.npy')+dx; rowsR=rowsL+9
bitL=[k for k in range(2,56) if k not in (6,15,24,33,42,51)]
bitR=[k for k in range(1,37) if k not in (5,14,23,32)]
L=lambda f:np.unpackbits(np.frombuffer(open(f,'rb').read(),np.uint8)).reshape(64,80)
A1=L('rom/gime86raw.bin'); R=L('rom/gimeraw.bin'); good=(A1==R)
hx=14
def feats(rows,cols,a,b):
    P=np.zeros((len(rows),len(cols),(b-a)*(2*hx+1)*3),np.float32)
    for i,y in enumerate(rows):
        for k,x in enumerate(cols):
            Y,X=int(round(y)),int(round(x)); p=T[Y+a:Y+b,X-hx:X+hx+1].astype(np.float32); P[i,k]=(p-p.mean()).ravel()
    return P
Z=np.zeros((64,80))
for (c0,c1,rows,cols) in ((0,48,rowsL,colsL[bitL]),(48,80,rowsR,colsR[bitR])):
    for par,(rr,a,b) in ((1,(rows[1:],-40,-8)),(0,(rows[:-1],8,40))):
        F=feats(rr,cols,a,b); lab=R[par::2,c0:c1]; g=good[par::2,c0:c1]
        d=F[g&(lab==1)].mean(0)-F[g&(lab==0)].mean(0); sc=F@d/np.linalg.norm(d)
        m1,m0=np.median(sc[g&(lab==1)]),np.median(sc[g&(lab==0)])
        Z[par::2,c0:c1]=(sc-(m1+m0)/2)/((m1-m0)/2)   # +1 ~ typical one, -1 ~ typical zero
B=(Z>0).astype(np.uint8)
np.save(f'rom/vote_{tag}.npy',Z)
print(tag,': differs from 1987 in',int((B!=R).sum()),'cells; on consensus cells error rate',round(float((B!=R)[good].mean()),4))
sus=np.argwhere(~good)
print(' disputed cells (acid1=1, 1987=0):',len(sus),' this image says 1987 on',int(sum(B[r,c]==R[r,c] for r,c in sus)))
print(' disputed z (sorted):',np.sort([round(float(Z[r,c]),2) for r,c in sus]).tolist())
print(' non-disputed cells where this image disagrees with both:',[(int(r),int(c),round(float(Z[r,c]),2)) for r,c in np.argwhere((B!=R)&good)])
