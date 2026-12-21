# Find the dot grid in a ROM-bits overlay image and report column/row pitches.
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open(sys.argv[1]).convert('L'))
m=a>128
print('shape',a.shape,'bright px',m.sum())
cols=m.sum(0); rows=m.sum(1)
def runs(v):
    r=[];i=0;n=len(v)
    while i<n:
        if v[i]:
            j=i
            while j<n and v[j]: j+=1
            r.append((i,j)); i=j
        else: i+=1
    return r
cr=runs(cols>0); rr=runs(rows>0)
print('col runs',len(cr)); print([ (a+b)//2 for a,b in cr])
print('row runs',len(rr)); print([ (a+b)//2 for a,b in rr])
