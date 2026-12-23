# Which naming of the three low bit wires of the 1987 horizontal counter fits? 48 ways (order and sense). The upper bits h3-h6 are traced, not fitted.
# x = n78192 (column 9 row 6037; its inverse is the ripple clock, row 6771 of column 10), y = column 10 row 7714, z = column 9 row 6424
from itertools import permutations,product
gates={ # name: (known inputs as (bit, value)), low wires used (value on the wire that the gate needs = 1)
 'c9 5532 -> end-of-line flip-flop c9 4696':({6:1,5:1,4:1},{'z':1}),
 'c9 5334 NAND5':({6:1,5:1,3:1},{'x':1,'z':1}),
 'c9 6158 NAND8 (row 6314 taken as h5; n77667 left out)':({6:1,5:1,4:0,3:0},{'x':1,'z':1}),
 'c9 6856 NAND8 (rows 6908, 7116 left out)':({6:0,4:1,3:0},{'x':0,'y':1,'z':1}),
 'c10 7628 NAND4':({3:1},{'x':1,'y':1,'z':1})}
def first(order,sense):
    r=[]
    for k,(up,lo) in gates.items():
        ok=[c for c in range(128) if all((c>>b&1)==v for b,v in up.items()) and all(((c>>order['xyz'.index(w)]&1)^sense['xyz'.index(w)])==v for w,v in lo.items())]
        r.append(ok[0] if ok else None)
    return r
want=[113,109,101,19,15]   # Luc Dion's 1987 sync start; 1986 decodes for the border end, picture end, picture start, burst end
if __name__=='__main__':
    rows=sorted(((sum(a==b for a,b in zip(first(o,s),want)),o,s,first(o,s)) for o in permutations(range(3)) for s in product((0,1),repeat=3)),reverse=True)
    print(list(gates)); print('want',want)
    for r in rows[:4]: print(r[0],'of 5: x,y,z = h%d,h%d,h%d'%r[1],'inverted',r[2],'first counts',r[3])
