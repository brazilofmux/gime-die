# On which dot does a palette write change the picture? Compares Daniel Spears' photos of GPALGAP5 (coco-workshop/gime-data, gime87/photos,
# CC BY-SA 4.0, not copied here) with the dots of the model (cpp/examples/ruler.txt), blur fitted.   usage: palmark87.py folder-with-gpalgap5-step1.jpg-and-step3.jpg
# Dots are counted from the middle of the last dark stripe before the mark.
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as gf
from scipy.optimize import minimize
P=1.333
def photo(step,rows,gapdots,tol):
    im=np.asarray(Image.open(f'{sys.argv[1]}/gpalgap5-step{step}.jpg').convert('RGB')).astype(float); acc=[]
    for y in range(*rows):
        p=im[y-1:y+2,110:820].mean(0); g=np.convolve(p[:,1],[.25,.5,.25],'same')
        m=[i for i in range(2,len(g)-2) if g[i]<g[i-1] and g[i]<=g[i+1] and g[i]<150]; d=np.diff(m)
        k=[i for i in range(len(d)) if abs(d[i]-gapdots*P)<tol]
        if len(k)!=1: continue
        a=m[k[0]]; b=m[k[0]+1]; par=lambda i:i+.5*(g[i-1]-g[i+1])/(g[i-1]-2*g[i]+g[i+1]); A,B=par(a),par(b)
        if abs((B-A)/P-gapdots)>.5: continue
        if A<20 or B>len(g)-20: continue
        t=A+(np.arange(-8,gapdots+8.01,.25))*(B-A)/gapdots
        acc.append(np.stack([np.interp(t,np.arange(len(g)),p[:,c]) for c in range(3)],1))
    acc=np.array(acc); return len(acc),np.median(acc,0)
def scene(gapdots,change,q):
    # dark centre at 0; dots sampled 1/8; before: white stripes, dark at 0,-4..; solid between; after change yellow; dark at gap, gap+4..
    t=np.arange(-24,gapdots+24,.125); dark=((t<=1)|(t>=gapdots-1))&(((t+1)%4)<2)
    w,y,kw,ky=q[0:3],q[3:6],q[6:9],q[9:12]
    late=t>=change; c=np.where(late[:,None],np.where(dark[:,None],ky,y),np.where(dark[:,None],kw,w)); return t,c
M=np.array([[.299,.587,.114],[-.169,-.331,.5],[.5,-.419,-.081]]); Mi=np.linalg.inv(M)
def render(gapdots,change,q,sl,sc,ts):
    t,c=scene(gapdots,change,q); yc=c@M.T; yc=np.stack([gf(yc[:,0],sl*8),gf(yc[:,1],sc*8),gf(yc[:,2],sc*8)],1); r=yc@Mi.T
    return np.stack([np.interp(ts,t,r[:,k]) for k in range(3)],1)
for step,rows,gap,tol,model in ((3,(45,650),16,2.5,7),(1,(75,430),8,1.6,3)):
    n,ph=photo(step,rows,gap,tol); ts=np.arange(-8,gap+8.01,.25); res=[]
    for ch in np.arange(1,gap-.9,1):
        best=1e9
        for sc in (.6,1.,1.5,2.,2.6,3.2):
            for sl in (.5,.7,.9,1.1):
                # colours enter linearly: least squares for the 12 values
                X=[]
                for j in range(12):
                    q=np.zeros(12); q[j]=1; X.append(render(gap,ch,q,sl,sc,ts).ravel())
                X=np.array(X).T; s,*_=np.linalg.lstsq(X,ph.ravel(),rcond=None); e=np.sqrt(np.mean((X@s-ph.ravel())**2))
                if e<best: best=e; arg=(sc,sl,s.astype(int))
        res.append((round(best,2),ch,arg[0],arg[1]))
    print('step',step,'rows',n,'model says',model); [print('  change at',r[1],'rms',r[0],'blur chroma/luma',r[2:]) for r in res]
