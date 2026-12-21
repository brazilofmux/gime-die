# For given chars, list each pixel's raw ROM cell (row, col) using Sean Riddle's mapping, plus overlay x,y.
import sys
sub=[(0,4),(15,11),(1,2),(14,13),(6,3),(9,12),(7,5),(8,10)]
# overlay centers (87acid2rombits.jpg): column x for raw col, row y for raw row
X=[755,787,821,854,916,951,982,1017,1049,1081,1114,1149,1212,1246,1279,1313,1343,1377,1410,1441,1506,1540,1572,1606,1639,1671,1703,1735,1801,1836,1868,1901,1932,1966,1998,2031,2097,2130,2162,2196,2227,2261,2294,2327,2390,2424,2456,2490,4217,4250,4282,4316,4380,4413,4447,4479,4512,4545,4578,4610,4677,4710,4741,4775,4806,4841,4872,4906,4971,5004,5037,5069,5101,5134,5167,5200,5265,5299,5332,5365]
Y0,DY=1605,(3945-1605)/63
def cell(ch,r,c):
    s=sub[r][ch%2]; off=15-s if c in(1,3) else s
    b=(ch//2)*80+c*16+off; return b//80,b%80
raw=open(sys.argv[1],'rb').read()
bit=lambda b:(raw[b>>3]>>(7-(b&7)))&1
for spec in sys.argv[2:]:
    ch,r,c=map(lambda s:int(s,0),spec.split(','))
    R,C=cell(ch,r,c)
    print(f'char {ch:#04x} row {r} col {c}: raw row {R} col {C} = {bit(R*80+C)}  overlay x={X[C]} y={Y0+R*DY:.0f}')
