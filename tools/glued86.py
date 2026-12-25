# Which cells of the 1986 map are really two or more cells glued together?  usage: glued86.py [out.csv] [min height = 200]
# Looks inside every tall cell for copies of the common, smaller cells (transistor photo, both ways up). A find counts only
# if bare field lies above and below it, as between real cells. (cellsplit86.py did this for types that occur once only.)
import os, sys, json, csv, numpy as np; from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import desc, ncc_map
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{G}/cells86'
P = json.load(open(f'{O}/cells2.json')); T = np.array(json.load(open(f'{O}/types_cells2.json'))['cl']); H = np.array([b - a for _, a, b in P]); n = np.bincount(T)
col = [np.load(f'{O}/col{c:02d}.npy', mmap_mode='r') for c in range(20)]; mask = [np.unpackbits(np.load(f'{O}/mask{c:02d}.npy'), axis=1)[:, 95:445].sum(1) for c in range(20)]
MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 200
def templates():
    R = []
    for t in np.nonzero(n >= 3)[0]:
        i = np.nonzero(T == t)[0]; h = H[i]
        if t == 434 or not 60 <= np.median(h) <= 420: continue
        for j in i[np.argsort(abs(h - np.median(h)))][:2]:                          # two copies: one may be a poor picture
            c, a, b = P[j]; D = desc(col[c], a, b)[6:-6, 6:-6]
            R += [(int(t), b - a, k, D[::s]) for k, s in enumerate((1, -1))]
    return R
def bare(c, y): m = mask[c][max(0, y - 2300 - 14):y - 2300 + 14]; q = m <= 2; return any(q[i:i + 4].all() for i in range(len(q) - 3))
def one(i):
    c, a, b = P[i]; D = desc(col[c], a, b); F = []
    for t, h, k, Q in R:
        if h > .85 * (b - a) or Q.shape[1] > D.shape[1] or Q.shape[0] > D.shape[0]: continue
        r = ncc_map(Q, D).max(1)
        for _ in range(3):
            y = int(np.argmax(r)); v = float(r[y])
            if v < .62: break
            r[max(0, y - h // 5):y + h // 5 + 1] = -1; y = a - 12 + 2 * y                    # desc() starts 12 px above the cell
            if bare(c, y) and bare(c, y + h): F.append((v, y, y + h, t, k))
    F.sort(key=lambda f: -(f[0] - .5) * (f[2] - f[1])); K = []
    for f in F:
        if all(f[2] <= g[1] + 10 or f[1] >= g[2] - 10 for g in K): K.append(f)
    return i, sorted(K, key=lambda f: f[1])
R = templates()
if __name__ == '__main__':
    W = [i for i in range(len(P)) if H[i] >= MIN and T[i] != 434]; w = []
    print(len({r[0] for r in R}), 'template types,', len(W), 'tall cells')
    with Pool(10) as p:
        for i, K in p.imap(one, W, chunksize=2):
            if K: w.append((i, K))
    out = [(P[i][0], P[i][1], P[i][2], int(T[i]), int(n[T[i]]), round(sum(k[2] - k[1] for k in K) / H[i], 2), ' '.join(f't{t}{"^" if k else ""}@{y-P[i][1]}+{z-y}:{v:.2f}' for v, y, z, t, k in K)) for i, K in w]
    if len(sys.argv) > 1: csv.writer(open(sys.argv[1], 'w')).writerows(out)
    print(len(out), 'with something inside')
    for o in sorted(out, key=lambda o: (o[3], o[0])): print(*o)
