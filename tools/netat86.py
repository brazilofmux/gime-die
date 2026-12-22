import sys; pts=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['tools']; from cellnets86 import *
for a in pts:
    n,x,y,l=a.split(':'); print('##',a); 
    for t in go(float(x),float(y),l): print('   ',*t)
