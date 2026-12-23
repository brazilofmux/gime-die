# find copies of the 680 px flip-flop + bus driver cell of the 1987 (six: columns 0 0 1 1 2 3). usage: bigcell87.py dir
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import sys; S=sys.argv[1]  # working directory (nets87k.npz, avg87.npy)
XS=[9517,10277,11017,11754,12548,13271,14229,15076,15906,16785,17726,18767,19790,20784,3126,3742,4291,5020,5647,6427,7149,7965,8833,9650,10710,11718,12657,13572,14382,15315,16129,16913,17666,18388,19101,19869,20660,21423]
def n(a): a=a-a.mean(); return a/(a.std()+1e-6)
def job(c):
    M=np.load(S+'/avg87.npy',mmap_mode='r'); k=6
    refs=[n(sum(n(np.array(M[y:y+680,x-150:x+150],float)[2::k,2::k]) for x,y in ((9517,10958),(10277,10958),(11017,10958),(9517,10090),(10277,9914))))]
    refs.append(refs[0][::-1]); x=XS[c]; top,bot=(2950,11720) if c<14 else (13290,21150)
    A=np.array(M[top:bot,x-162:x+162],float)[2::k,2::k]; o=[]
    for f,r in enumerate(refs):
        h,w=r.shape
        for y in range(0,A.shape[0]-h):
            b=max(float((r*n(A[y:y+h,dx:dx+w])).mean()) for dx in range(0,A.shape[1]-w+1))
            o.append((b,top+y*k,f))
    o.sort(reverse=True); keep=[]
    for q in o:
        if q[0]<.4: break
        if all(abs(q[1]-z[1])>300 for z in keep): keep.append(q)
    return c,[(round(a,2),b,f) for a,b,f in keep]
if __name__=='__main__':
    with ProcessPoolExecutor(6) as e:
        for c,k in e.map(job,range(38)):
            if k: print(c,k)
