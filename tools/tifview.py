# Crop/downsample an uncompressed TIFF. usage: tifview.py file.tif out.jpg x0 y0 x1 y1 maxside  (0 for x1/y1 = full)
import sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tifmap import tifmap
from PIL import Image
a=tifmap(sys.argv[1]); H,W=a.shape[:2]
x0,y0,x1,y1=(int(v) for v in sys.argv[3:7]); x1=x1 or W; y1=y1 or H; m=int(sys.argv[7])
s=max(1,max(x1-x0,y1-y0)//m)
Image.fromarray(np.ascontiguousarray(a[y0:y1:s,x0:x1:s])).save(sys.argv[2],quality=90)
print(W,H,'step',s)
