# how often each row of the latch cells has a wire leaving left / right / both sides, whole chip
import csv,sys,numpy as np,collections
S=sys.argv[1]  # working directory with nets87k.npz
z=np.load(S+'/nets87k.npz'); s=z['seg']; H=s[s[:,0]==1]
rows=range(8,300,2); L=collections.Counter(); R=collections.Counter(); B=collections.Counter(); n=0
for r in csv.reader(open('maps/cells87.csv')):
    if r[4:5] and r[4] in('85','90'):
        c,x,y0,y1=map(int,r[:4]); up=(r[4]=='85')==('flip' not in r[5]); n+=1
        q=(lambda o:(y0+o if up else y1-o) if r[4]=='85' else (y1-298+o if up else y0+298-o))
        for o in rows:
            y=q(o); h=H[abs(H[:,5]-y)<=5]
            l=((h[:,1]<x-230)&(h[:,2]>x-215)).any(); k=((h[:,1]<x+215)&(h[:,2]>x+230)).any()
            L[o]+=l; R[o]+=k; B[o]+=l and k
print(n,'cells'); 
for o in rows: 
    if o%4==0: print(o,'L',L[o],'R',R[o],'both',B[o],'expected both if unrelated',round(L[o]*R[o]/n,1))
