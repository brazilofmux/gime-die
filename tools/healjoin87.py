# Joins the breaks listed in maps/heal87.csv. usage: healjoin87.py dir   (nets87j.npz -> nets87k.npz)
import numpy as np,csv,sys
S=sys.argv[1]; z=dict(np.load(S+'/nets87j.npz')); s=z['seg']; r=z['root'].copy(); n=0; miss=0
for q in csv.reader(open('maps/heal87.csv')):
    if not q[0].isdigit(): continue
    l,a,b,c=map(int,q[:4]); i=[k for k in np.flatnonzero((s[:,0]==l)&(abs(s[:,2]-a)<=8)) if abs(s[k,4]-c)<=10]; j=[k for k in np.flatnonzero((s[:,0]==l)&(abs(s[:,1]-b)<=8)) if abs(s[k,3]-c)<=10]
    if i and j: r[r==r[j[0]]]=r[i[0]]; n+=1
    else: miss+=1
z['root']=r; np.savez(S+'/nets87k.npz',**z); print('healed',n,'missed',miss)
