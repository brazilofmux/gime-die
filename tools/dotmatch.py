import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a=np.asarray(Image.open(sys.argv[1]).convert('L'))>128
raw=np.unpackbits(np.frombuffer(open(sys.argv[2],'rb').read(),np.uint8)).reshape(64,80)
def centers(v):
    r=[];i=0;n=len(v)
    while i<n:
        if v[i]:
            j=i
            while j<n and v[j]: j+=1
            r.append((i+j)//2); i=j
        else: i+=1
    return r
cx=centers(a.sum(0)>0); ry=centers(a.sum(1)>0)
img=np.array([[a[y-6:y+7,x-6:x+7].any() for x in cx] for y in ry]).astype(np.uint8)  # 64 x ncols
print('image grid',img.shape,'ones',img.sum(),'raw ones',raw.sum())
used=set()
for i,x in enumerate(cx):
    d=[(int((img[:,i]!=raw[:,j]).sum()),j) for j in range(80)]
    d.sort(); best=d[0]
    print(f'img col {i:2d} x={x:5d} -> raw col {best[1]:2d} (diff {best[0]}, next {d[1][0]})')
    used.add(best[1])
print('raw cols with no image column:',[j for j in range(80) if j not in used],
      'their ones:',[int(raw[:,j].sum()) for j in range(80) if j not in used])
