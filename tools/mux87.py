# The large 1987 cell (column 7 8050-9160, copy column 8 7283-8383) from its transistors: is it an 8-to-1 selector?
# Each transistor: (gate row in copy 1, gate net, end, end). Left strip = N, right strip = P. All 2048 input states are tried.
# Read on the photo: which gates share a poly wire, and the supply contacts. Joined through metal and partly INFERRED: a1/s1, a0/s0
# at their other gates, a2 against s2, and the wires y5 -> 8361 and y3..y6 to the next stage.
from itertools import product
N=[(8091,'y0','0','OUT'),(8131,'y1','0','a'),(8151,'a2','a','y0'),(8181,'s2','y0','b'),(8201,'y2','b','0'),(8232,'s2','0','a2'),
 (8312,'s1','a1','0'),(8343,'y5','0','c'),(8362,'a1','c','y1'),(8415,'y6','y1','d'),(8435,'s1','d','0'),
 (8465,'a1','0','e'),(8484,'y3','e','y2'),(8535,'y4','y2','f'),(8554,'s1','f','0'),
 (8585,'d0','0','g'),(8605,'a0','g','y3'),(8657,'s0','y3','h'),(8677,'d1','h','0'),
 (8745,'a0','0','i'),(8765,'d2','i','y4'),(8850,'d3','y4','j'),(8870,'s0','j','0'),
 (8905,'a0','0','k'),(8925,'d4','k','y5'),(8975,'d5','y5','l'),(8995,'s0','l','0'),
 (9025,'a0','0','m'),(9045,'d6','m','y6'),(9081,'d7','y6','n'),(9100,'s0','n','0'),(9115,'s0','0','a0')]
P=[(8081,'y0','1','OUT'),(8131,'s2','1','A'),(8151,'y1','A','y0'),(8181,'a2','y0','B'),(8201,'y2','B','1'),(8232,'s2','1','a2'),
 (8295,'s1','a1','1'),(8330,'s1','1','C'),(8365,'y5','C','y1'),(8395,'a1','y1','D'),(8415,'y6','D','1'),
 (8447,'s1','1','E'),(8480,'y3','E','y2'),(8515,'a1','y2','F'),(8535,'y4','F','1'),
 (8605,'d0','1','G'),(8640,'s0','G','y3'),(8670,'a0','y3','H'),(8690,'d1','H','1'),
 (8761,'d2','1','I'),(8782,'s0','I','y4'),(8830,'a0','y4','J'),(8850,'d3','J','1'),
 (8880,'s0','1','K'),(8915,'d4','K','y5'),(8950,'d5','y5','L'),(8970,'a0','L','1'),
 (8998,'s0','1','M'),(9045,'d6','M','y6'),(9081,'d7','y6','Q'),(9101,'a0','Q','1'),(9130,'s0','1','a0')]
bad=0
for bits in product((0,1),repeat=11):
    v=dict(zip(['d%d'%i for i in range(8)]+['s0','s1','s2'],bits))
    for node in ('a0','a1','a2','y3','y4','y5','y6','y1','y2','y0','OUT'):
        r=[]
        for T,on,src in ((N,1,'0'),(P,0,'1')):
            seen={src}; go=True
            while go:
                go=False
                for _,g,a,b in T:
                    if g in v and v[g]==on and (a in seen)!=(b in seen): seen|={a,b}; go=True
            r.append(node in seen)
        if r[0]==r[1]: bad+=1; v[node]=None
        else: v[node]=int(r[1])
    v['idx']=v['s0']+2*v['s1']; hi=[v['d%d'%(v['idx']+4*h)] for h in (0,1)]
    v['ok0']=v['OUT']==hi[v['s2']]; v['ok1']=v['OUT']==hi[1-v['s2']]
    if bits==(0,)*11: ok0=ok1=0
    ok0+=v['ok0']; ok1+=v['ok1']
print('nodes floating or shorted:',bad); print('output = d[s2 s1 s0]:',ok0,'of 2048;  with s2 inverted:',ok1)
