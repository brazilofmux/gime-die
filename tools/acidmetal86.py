# Transistor photo and metal photo of one stretch of a cell column, side by side at the same scale, with metal y marked every 35 px row.
# Works for column 16, which look86.py can't (no single stitch covers it). usage: acidmetal86.py column y0 y1 out.png [scale]
import sys,os,numpy as np; A=sys.argv[:]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import viapins86 as V; sys.argv=A; from PIL import Image,ImageDraw
CC=[24802,23907,23013,22081,21099,20062,19050,17907,16784,15193,14031,12943,11813,10478,9368,8145,7044,5897,4972,3979]
c,y0,y1=map(int,sys.argv[1:4]); out=sys.argv[4]; k=float(sys.argv[5]) if len(sys.argv)>5 else 1.6; B=int(24298-1-20+V.fit['dy'][2]-2300)   # strip row = B - metal y
a=np.load(f'cells86/col{c:02d}.npy',mmap_mode='r'); s=np.asarray(a[B-y1:B-y0],float); s=s.mean(2) if s.ndim==3 else s; s=s[::-1,::-1]; w=s.shape[1]
g=np.load('tiles86/g2.npy',mmap_mode='r'); m=np.asarray(g[y0//2:y1//2,(CC[c]-w//2)//2:(CC[c]+w//2)//2],float)
def im(q,W,h):
    a,b=np.percentile(q,[1,99]); return Image.fromarray(((q-a)/(b-a)*255).clip(0,255).astype('uint8')).resize((W,h),3).convert('RGB')
W,h=int(w*k),int((y1-y0)*k); O=Image.new('RGB',(2*W+60,h)); O.paste(im(s,W,h),(0,0)); O.paste(im(m,W,h),(W+60,0)); d=ImageDraw.Draw(O)
for y in range(-(-y0//50)*50,y1,50): d.text((W+8,(y-y0)*k-5),str(y),fill=(255,220,0)); d.line((W+45,(y-y0)*k,W+60,(y-y0)*k),fill=(255,220,0)); d.line((W,(y-y0)*k,W+6,(y-y0)*k),fill=(255,220,0))
O.save(out); print(O.size)
