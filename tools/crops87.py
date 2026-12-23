# Several crops of the averaged 1987 metal picture side by side, with coordinates. usage: crops87.py dir out.png scale x0:y0:x1:y1 ...
import numpy as np,sys; from PIL import Image,ImageDraw
S=sys.argv.pop(1); M=np.load(S+'/avg87.npy',mmap_mode='r'); k=float(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    x0,y0,x1,y1=map(int,a.split(':')); g=np.array(M[y0:y1,x0:x1],dtype=float); g=np.clip((g-25)/190,0,1)**.8*255
    im=Image.fromarray(g.astype('u1')).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.BICUBIC).convert('RGB'); d=ImageDraw.Draw(im)
    for v in range(x0-x0%50+50,x1,50): d.line(((v-x0)*k,0,(v-x0)*k,8),fill='yellow'); d.text(((v-x0)*k+2,8),str(v),fill='red')
    for v in range(y0-y0%50+50,y1,50): d.line((0,(v-y0)*k,8,(v-y0)*k),fill='yellow'); d.text((10,(v-y0)*k-6),str(v),fill='red')
    ims.append(im)
q=Image.new('RGB',(sum(i.width+10 for i in ims),max(i.height for i in ims))); X=0
for i in ims: q.paste(i,(X,0)); X+=i.width+10
q.save(sys.argv[1]); print(q.size)
