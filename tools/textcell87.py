# average the six copies of the 1987 text shift register cell, metal and acid; drawing of the driver end. usage: textcell87.py dir
import numpy as np,sys
from PIL import Image,ImageDraw
S=sys.argv[1]  # working directory
M=np.load(S+'/avg87.npy',mmap_mode='r'); A=np.load(S+'/a3.npy',mmap_mode='r')
print(A.shape,M.shape)
def n(a): a=a-a.mean(); return a/(a.std()+1e-6)
def cut(P,x,y,h,f):
    g=np.array(P[y:y+h,x-190:x+190],float); return n(g[::-1] if f else g)
def best(P,ref,x,y,h,f,r=14):
    b=(-9,)
    for dy in range(-r,r+1,2):
        for dx in range(-r,r+1,2):
            g=cut(P,x+dx,y+dy,h,f); c=float((g[::3,::3]*ref[::3,::3]).mean())
            if c>b[0]: b=(c,dx,dy)
    return b
C=[(9517,10960,0),(9517,10090,0),(10277,10960,0),(10277,9914,0),(11017,10960,0),(11754,10468,1)]
H=700; O=[]
for P,nm in ((M,'metal'),(A,'acid')):
    ref=cut(P,9517,10960,H,0); acc=[]
    for x,y,f in C:
        c,dx,dy=best(P,ref,x,y-(20 if f else 0),H,f); print(nm,x,y,round(c,2),dx,dy); 
        if c>.3: acc.append(cut(P,x+dx,y-(20 if f else 0)+dy,H,f))
    O.append(np.mean(acc,0))
np.save(S+'/big.npy',np.array(O))
def im(g,k):
    a,b=np.percentile(g,[1,99]); return Image.fromarray((np.clip((g-a)/(b-a),0,1)*255).astype('u1')).resize((int(g.shape[1]*k),int(g.shape[0]*k)),1).convert('RGB')
k=3.2; y0=430
q=Image.new('RGB',(2*int(380*k)+10,int((H-y0)*k)))
for j,g in enumerate((O[1],O[0])):
    i=im(g[y0:],k); d=ImageDraw.Draw(i)
    for v in range(y0-y0%20+20,H,20): d.text((1,(v-y0)*k-5),str(v),fill='red')
    for v in range(-150,190,50): d.text(((v+190)*k,1),str(v),fill='red')
    q.paste(i,(j*(int(380*k)+10),0))
q.save(S+'/m3.png'); print(q.size)
