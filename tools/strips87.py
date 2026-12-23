# strips87.py metal.npy out.png V:x:y0:y1 | H:y:x0:x1 ... : shows a wire end to end in strips, to check by eye that it is ONE wire.
# metal.npy = the 1987 metal picture as a 2-d array. Rounded ends with bare chip between them = two wires on one line, which the tracer joins.
import sys,numpy as np
from PIL import Image,ImageDraw
M=np.load(sys.argv[1],mmap_mode='r'); L=1100; T=[]
for a in sys.argv[3:]:
    k,c,s,e=a.split(':'); c,s,e=int(c),int(s),int(e)
    for q in range(s,e,L-50):
        z=min(q+L,e+20)
        p=np.array(M[c-60:c+60,q:z] if k=='H' else M[q:z,c-60:c+60].T,float)      # vertical wires are laid on their side
        p=np.clip((p-p.min())/max(1,np.percentile(p,99)-p.min()),0,1)
        im=Image.fromarray((p*255).astype('u1')).resize((int((z-q)*1.6),192),3).convert('RGB'); d=ImageDraw.Draw(im)
        for t in range(0,z-q,100): d.text((t*1.6,1),str(q+t),fill='red')
        d.text((1,90),k+str(c),fill='blue'); T.append(im)
w=Image.new('RGB',(int(L*1.6),200*len(T)))
for i,t in enumerate(T): w.paste(t,(0,i*200))
w.save(sys.argv[2]); print(w.size)
