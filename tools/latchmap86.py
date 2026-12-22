# Registers (latches sharing both clock wires) from latchnets.json: shuffle test for the data wires, and maps/page/latches.jpg.
import json, os, random, itertools, collections, numpy as np
from PIL import Image, ImageDraw
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = {o['id']: o for o in json.load(open(f'{G}/cells86/latches.json'))}; P = json.load(open(f'{G}/cells86/latchnets.json'))['pins']
g = lambda i, p: P.get(f'{i}:{p}'); par = {i: i for i in L}
def f(i):
    while par[i] != i: i = par[i]
    return i
for a, b in itertools.combinations(L, 2):
    if g(a, 'C') and g(a, 'C') == g(b, 'C') and g(a, 'CB') and g(a, 'CB') == g(b, 'CB'): par[f(a)] = f(b)
R = collections.defaultdict(list); [R[f(i)].append(i) for i in L]; R = sorted((v for v in R.values() if len(v) > 1), key=lambda v: (-len(v), v)); nm = {i: k for k, v in enumerate(R) for i in v}
print(len(R), 'registers', [len(v) for v in R]); ids = [i for i in nm if g(i, 'D')]; D = {i: g(i, 'D') for i in ids}
cnt = lambda d: sum(1 for a, b in itertools.combinations(ids, 2) if d[a] == d[b] and nm[a] == nm[b]); r = random.Random(1); c = []
nb = {i: [j for j in ids if abs(L[i]['col'] - L[j]['col']) <= 1 and abs(L[i]['y'] - L[j]['y']) < 2500] for i in ids}
for _ in range(2000):
    d = dict(D)
    for i in ids: j = r.choice(nb[i]); d[i], d[j] = d[j], d[i]
    c.append(cnt(d))
print('pairs sharing D', sum(1 for a, b in itertools.combinations(ids, 2) if D[a] == D[b]), 'in one register', cnt(D), '| shuffled mean %.1f, P(0) %.4f' % (np.mean(c), c.count(0) / len(c)))
C = ['#ff3b30', '#34c759', '#bf5af2', '#0a84ff', '#ffd60a', '#ff9f0a', '#64d2ff', '#ff6482', '#a0e0a0', '#30d5c8', '#c0ff3e', '#ffffff', '#d0a070', '#8090ff', '#ff80ff']
m = np.load(f'{G}/tiles86/g2.npy', mmap_mode='r'); s = 1500 / 28708; q = np.asarray(m[::3, ::3], np.float32); a, b = np.percentile(q, [1, 99]); im = Image.fromarray((np.clip((q - a) / (b - a), 0, 1) * 125).astype(np.uint8)).resize((1500, int(24298 * s)), Image.LANCZOS).convert('RGB'); d = ImageDraw.Draw(im)
for i, o in L.items():
    k = nm.get(i); x, y, w = o['cx'] * s, o['y'] * s, 190 * s; box = (x - w, y, x + w, y + 191 * s)
    if k is not None and len(R[k]) >= 3: d.rectangle(box, fill=C[k % len(C)])
    else: d.rectangle(box, outline='#d0d0d0')
for i in (20, 26): o = L[i]; x, y = o['cx'] * s, o['y'] * s + 5; d.ellipse((x - 24, y - 24, x + 24, y + 24), outline='white', width=3)
im.save(f'{G}/maps/page/latches.jpg', quality=86)
