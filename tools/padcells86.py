# Compare the I/O cell around each pad (pad opening masked) and check groupings against the predicted pin kinds.
import json, sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from padmap86 import pin_of_pad, PINS, KIND
from scipy import ndimage as nd
S=sys.argv[1]
s=np.load(S+'/met6.npy').astype(np.float32).mean(2); P=json.load(open(os.path.join(os.path.dirname(__file__),'pads86_scaled6.json')))
F=[]
for side,x,y in P:
    k={'T':0,'R':1,'B':2,'L':3}[side]
    big=s[y-200:y+200,x-200:x+200]; t=np.rot90(big,k)   # die edge up, core down
    t=t[120:400,80:320].copy()                          # pad (centre at 80,120 local) + inward cell
    t[0:160,40:200]=np.nan                              # mask the pad opening and ball
    t=nd.zoom(np.nan_to_num(t,nan=np.nanmean(t)),0.25)
    t=(t-t.mean())/t.std(); F.append(t.ravel())
F=np.array(F); C=F@F.T/F.shape[1]
kinds=[KIND[pin_of_pad(p)] for p in range(69)]
for p in range(69):
    nn=[q for q in np.argsort(-C[p]) if q!=p][:3]
    agree=sum(kinds[q]==kinds[p] for q in nn)
    print(f'{p:2d} {PINS[pin_of_pad(p)]:7s} {kinds[p]:6s} nearest: '+', '.join(f'{q}({kinds[q]},{C[p,q]:.2f})' for q in nn)+('' if agree>=2 else '   <-- mismatch'))
