# Is the 1987 burst cell (column 10 8995) the 1986 XOR (column 8 14978)? Slides the 1986 transistor picture over 1987 spots. Needs the scratch pictures (a3.npy, lb2a.png from look86.py).
import numpy as np
from PIL import Image
import os; S = os.environ['S'] + '/'
A=np.load(S+'a3.npy',mmap_mode='r')
from scipy import ndimage as nd
im=np.asarray(Image.open(S+'lb2a.png').convert('L'),float); im=nd.zoom(im,1/3.2,order=1)  # metal px, x0=16793-210,y0=14970
t=im[15:225,65:365]
def best(q):
    b=(-1,)
    for s in (1.0,.98,1.02):
        u=nd.zoom(t,s,order=1); u=(u-u.mean())/u.std()
        for y in range(0,q.shape[0]-u.shape[0],3):
            for x in range(0,q.shape[1]-u.shape[1],3):
                v=q[y:y+u.shape[0],x:x+u.shape[1]]; r=((v-v.mean())*u).mean()/v.std()
                if r>b[0]: b=(round(float(r),3),s,y,x)
    return b
print('burst cell',best(np.array(A[8950:9240,17530:17900],float)))
for y in (8480,8700,9230,9650,7490): print('other',y,best(np.array(A[y-40:y+250,17530:17900],float)))
