# 1987 horizontal counter: first count at which each traced gate fires. All names traced; only the sense (true, not inverted) of h0-h2 is inferred.
# h0 = column 12 5244 (row 7714 of column 10), h1 = 12 4546 (row 7749), h2 = 12 3715 (row 6037 of column 9), h3-h6 the ripple stages.
gates={'c9 5532 (end of line, D of flip-flop c9 4696)':{6:1,5:1,4:1,0:1},
 'c9 5334':{6:1,5:1,3:1,2:1,0:1},
 'c9 6158 (n77667 = NOT h1)':{6:1,5:1,4:0,3:0,2:1,1:0,0:1},
 'c9 5846':{6:1,5:0,4:1,3:1,2:1,1:0,0:1},
 'c9 6856 (rows 6908, 7116 not named)':{6:0,4:1,3:0,2:0,1:1,0:1},
 'c10 7628':{3:1,2:1,1:1,0:1}}
old=[112,109,101,93,19,15]   # the 1986 gates of the same jobs
def first(g): return next(c for c in range(128) if all(c>>b&1==v for b,v in g.items()))
print('gate, first count 1987, crystal/16 steps after the line starts: 1987 / 1986 (there count 0 comes twice)')
for (k,g),o in zip(gates.items(),old): n=first(g); print('  %-50s %3d   %3d / %3d'%(k,n,n,o+1))
