# Cells as recurring sequences of piece types: count n-grams of consecutive piece types along each column.
import json, numpy as np
from collections import Counter
P=json.load(open('cells86/pieces.json')); d=json.load(open('cells86/clustersB_0.7.json')); cl=d['cl']
seqs={}
for i,(c,a,b) in enumerate(P): seqs.setdefault(c,[]).append((a,b,cl[i]))
for c in seqs: seqs[c].sort()
def canon(t): return min(t,t[::-1])
C=Counter(); gaps=[]
for c,s in seqs.items():
    ids=[x[2] for x in s]
    gaps+= [s[k+1][0]-s[k][1] for k in range(len(s)-1)]
    for n in range(2,7):
        for k in range(len(ids)-n+1): C[(n,canon(tuple(ids[k:k+n])))]+=1
print('gap between consecutive pieces (px) percentiles',np.percentile(gaps,[10,25,50,75,90]))
for n in range(2,7):
    top=[(v,k[1]) for k,v in C.items() if k[0]==n and v>=3]
    print(f'n={n}: {len(top)} n-grams occurring >=3 times; top counts',sorted([v for v,_ in top],reverse=True)[:15])
