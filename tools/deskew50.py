# Remove a measured tilt from solved frame positions.
# usage: deskew50.py pos.json out.json ev eh     (errors in degrees, as angle50.py prints them: stitch minus metal)
# A vertical-wire error ev means x drifts by -tan(ev) per unit y too much: add +tan(ev)*(y-yc) to x.
# A horizontal-wire error eh: add +tan(eh)*(x-xc) to y.  Frames are not rotated (FROT stays 0): the tilt
# within one 400-px frame is under a pixel.
import sys, json, numpy as np
pos = json.load(open(sys.argv[1])); ev, eh = np.radians(float(sys.argv[3])), np.radians(float(sys.argv[4]))
P = np.array(list(pos.values())); xc, yc = P[:, 0].mean(), P[:, 1].mean()
out = {k: [round(x + np.tan(ev) * (y - yc), 2), round(y + np.tan(eh) * (x - xc), 2)] for k, (x, y) in pos.items()}
json.dump(out, open(sys.argv[2], 'w')); print('deskewed', len(out), 'frames about', (round(xc), round(yc)))
