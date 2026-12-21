# Extract 1986 GIME font ROM cells from gime86acid1.tif (uncompressed RGB TIFF).
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
f=sys.argv[1]; im=Image.open(f); W,H=im.size; t=im.tile[0]
a=np.memmap(f,np.uint8,'r',offset=t.offset,shape=(H,W,3))
X0,Y0,X1,Y1=3700,16900,9200,20000
g=a[Y0:Y1,X0:X1].astype(np.float32).mean(2)
# contact rows: rows where many bright small dots; use mean over left array strip
strip=g[:,300:2000].mean(1)
def peaks(v,period,thr=None):
    p=[]; 
    for i in range(2,len(v)-2):
        if v[i]==v[max(0,i-period//2):i+period//2].max(): p.append(i)
    return p
# dark horizontal box edges bracket contact rows; contact rows have lower mean than bright bands
inv=-np.convolve(strip,np.ones(9)/9,'same')
rows=[r for r in peaks(inv,60)]
print('candidate rows',len(rows),rows[:5],rows[-5:])
print('diffs',np.diff(rows).tolist())
np.save(sys.argv[2],g)
