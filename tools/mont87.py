# One row compared over all copies of a cell: scratch_dir column cell_y0 cell_y1 row_y out_name
# (scratch_dir holds avg87.npy = metal and a3.npy = acid photo; writes scratch_dir/out_name.png)
import sys,os
S,c,y0,y1,yr,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'copies87.py')).read().split("X=(cx+bx)[c]")[0].replace("sys.argv[2:5]","[%d,%d,%d]"%(c,y0,y1))
exec(src)
from PIL import Image,ImageDraw
X=(cx+bx)[c]; t=g(X-165,X+165,y0,y1); L=[]
for i,x in enumerate(cx+bx):
    lo,hi=(2950,11800) if i<14 else (13150,21150)
    s=g(x-195,x+195,lo,hi)
    for f,tt in ((0,t),(1,t[::-1])):
        r=match(s,tt.copy())
        while r.max()>0.6:
            k=int(r.argmax()); L.append((float(r[k]),i,lo+4*k,f)); r[max(0,k-25):k+25]=-1
L.sort(reverse=True); L=L[:14]
T=[]
for sc,i,y,f in L:
    x=(cx+bx)[i]; r=y+(yr-y0) if not f else y+(y1-yr)
    z=np.asarray(m[r-42:r+42,x-260:x+260]).astype(np.uint8)
    if z.ndim==3: z=z.mean(2).astype(np.uint8)
    if f: z=z[::-1]
    T.append((z,'%.2f c%d y%d f%d'%(sc,i,r,f)))
W=1040; H=150*len(T)//2+150
im=Image.new('L',(W+20,H)); d=ImageDraw.Draw(im)
for n,(z,l) in enumerate(T):
    px,py=(n%2)*530,(n//2)*150
    im.paste(Image.fromarray(z).resize((520,130 if z.shape[0]==84 else 84)),(px,py+14)); d.text((px,py),l,fill=255)
im.save(S+'/'+out+'.png'); print(out,[l for _,l in T])
