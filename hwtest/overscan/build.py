# Builds OVERSCAN.DSK (35 tracks, Disk BASIC) from overscan.asm and overscan.bas. The assembler here knows only what overscan.asm needs.
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); W = 362
def card():
    im = Image.new('P', (W, 192), 1); d = ImageDraw.Draw(im); d.fontmode = '1'; f, g = ImageFont.load_default(size=22), ImageFont.load_default(size=13)
    for x in range(0, W, 8): d.line((x, 0, x, 191), fill=9)
    for y in range(0, 192, 8): d.line((0, y, W, y), fill=9)
    d.rectangle((0, 0, W - 1, 191), outline=7); d.ellipse((92, 6, 271, 185), outline=4, width=4)
    for k in range(8): d.rectangle((6 + k * 44, 150, 42 + k * 44, 176), fill=k)
    def text(x, y, s, f, c): b = d.textbbox((x, y), s, font=f); d.rectangle((b[0] - 3, b[1] - 2, b[2] + 2, b[3] + 2), fill=1); d.text((x, y), s, font=f, fill=c)
    text(55, 36, '1987 GIME, %d DOTS' % W, f, 7); text(76, 70, '320 mode, opened into both borders', g, 3)
    text(4, 98, '<LEFT EDGE', g, 6); text(W - 86, 98, 'RIGHT EDGE>', g, 6); text(118, 124, 'Trick by Sock Master', g, 7)
    return np.array(im)
def pack(a):
    b = (a[:, 0::2] << 4 | a[:, 1::2]).astype(int); x = b.copy(); x[8:] ^= b[:-8]; x = x.ravel().tolist(); o, i = [], 0
    while i < len(x):
        j = i
        while j < len(x) and j - i < 128 and x[j] == 0: j += 1
        if j - i > 1 or j == len(x): o.append(0x80 + j - i - 1); i = j; continue
        j = i
        while j < len(x) and j - i < 127 and x[j:j + 2] != [0, 0]: j += 1
        o += [j - i] + x[i:j]; i = j
    return o
INH = dict(sync=0x13, rts=0x39, abx=0x3a, inca=0x4c, incb=0x5c, clrb=0x5f, decb=0x5a)
MEM = dict(suba=0x80, anda=0x84, bita=0x85, lda=0x86, sta=0x87, eora=0x88, adda=0x8b, cmpa=0x81, cmpx=0x8c, jsr=0x8d, ldx=0x8e, ldb=0xc6, stb=0xc7, ldd=0xcc, std=0xcd, ldu=0xce, ldy=0x108e)
RMW = dict(clr=0x4f, inc=0x4c, dec=0x4a, tst=0x4d, jmp=0x4e); WIDE = ('cmpx', 'ldx', 'ldy', 'ldd', 'ldu'); LEA = dict(leax=0x30, leay=0x31)
BR = dict(bra=0x20, brn=0x21, bls=0x23, bhs=0x24, blo=0x25, bne=0x26, beq=0x27, bmi=0x2b)
REG = dict(d=0, x=1, y=2, u=3, pc=5, a=8, b=9); PUSH = dict(cc=1, d=6, x=16, y=32, pc=128)
def assemble(text, data):
    sym = {}
    def val(e, pc): return eval(re.sub(r'\$([0-9a-fA-F]+)', r'0x\1', e).replace('*', str(pc)), {}, sym)
    for last in (False, True):
        out, pc, org = [], 0, 0
        def v(e):
            try: return val(e, pc)
            except NameError:
                if last: raise
                return 0
        for line in text.splitlines():
            m = re.match(r'(\w+)?\s*(\w+)?\s*([^\s;]*)', line.split(';')[0]); lab, op, arg = m.groups()
            if op == 'equ': sym[lab] = v(arg); continue
            if lab: sym[lab] = pc
            if not op: continue
            if op == 'org': pc = org = v(arg); continue
            if op == 'fcb': c = [v(x) & 255 for x in arg.split(',')]
            elif op == 'rmb': n, f = arg.split(','); c = [v(f)] * v(n)
            elif op == 'incdata': c = data
            elif op in INH: c = [INH[op]]
            elif op == 'orcc': c = [0x1a, v(arg[1:])]
            elif op == 'tfr': a, b = arg.split(','); c = [0x1f, REG[a] << 4 | REG[b]]
            elif op in ('pshs', 'puls'): c = [0x34 + (op == 'puls'), sum(PUSH[x] for x in arg.split(','))]
            elif op == 'lbne': r = v(arg) - pc - 4 & 0xffff; c = [0x10, 0x26, r >> 8, r & 255]
            elif op in BR or op in ('lbra', 'lbsr'):
                if op in BR: r = v(arg) - pc - 2; assert not last or -128 <= r < 128, line; c = [BR[op], r & 255]
                else: r = v(arg) - pc - 3 & 0xffff; c = [0x16 + (op == 'lbsr'), r >> 8, r & 255]
            else:
                if arg.startswith('#'): n = v(arg[1:]); c = [MEM[op]] + ([n >> 8, n & 255] if op in WIDE else [n & 255])
                elif arg.startswith('['): n = v(arg[1:-1]); c = [0x6e, 0x9f, n >> 8, n & 255]
                elif ',' in arg:
                    o, r = arg.split(','); k = 'xyu'.index(r[0]) << 5
                    p = [0x80 | k | (0 if r.endswith('+') else 4)] if not o else [0x85 | k] if o == 'b' else [k | v(o) & 31]
                    c = [LEA[op] if op in LEA else RMW[op] + 0x20 if op in RMW else MEM[op] + 0x20] + p
                else: n = v(arg); c = [RMW[op] + 0x30 if op in RMW else MEM[op] + 0x30, n >> 8, n & 255]
                if c[0] > 255: c = [c[0] >> 8, c[0] & 255] + c[1:]
            out += c; pc += len(c)
    return org, bytes(out), sym
def disk(files):                                                                # name, extension, type, ASCII flag, bytes
    d = bytearray(b'\xff' * (35 * 18 * 256)); fat = bytearray(b'\xff' * 68 + bytes(188)); entries = b''; g = 32
    at = lambda track, sector: (track * 18 + sector - 1) * 256
    for name, ext, kind, flag, data in files:
        need = max(1, -(-len(data) // 2304)); chain = list(range(g, g + need)); g += need
        for i, k in enumerate(chain):
            part = data[i * 2304:(i + 1) * 2304]; t = k // 2; t += t > 16; p = at(t, 1 + 9 * (k % 2)); d[p:p + len(part)] = part
            fat[k] = chain[i + 1] if i + 1 < need else 0xc0 | -(-len(part) // 256)
        entries += name.ljust(8).encode() + ext.encode() + bytes([kind, flag, chain[0]]) + ((len(data) - 1) % 256 + 1).to_bytes(2, 'big') + bytes(16)
    d[at(17, 2):at(17, 3)] = fat; d[at(17, 3):at(17, 3) + len(entries)] = entries; return bytes(d)
def program(): return assemble(open(here + '/overscan.asm').read(), pack(card()))
if __name__ == '__main__':
    org, code, sym = program(); print('code and picture: %04X-%04X, picture %d bytes' % (org, org + len(code) - 1, len(pack(card())))); assert org + len(code) <= 0x7f00
    b = b'\x00' + len(code).to_bytes(2, 'big') + org.to_bytes(2, 'big') + code + b'\xff\x00\x00' + sym['show'].to_bytes(2, 'big')
    bas = open(here + '/overscan.bas').read().replace('\n', '\r').encode()
    open(here + '/OVERSCAN.DSK', 'wb').write(disk([('OVERSCAN', 'BAS', 0, 255, bas), ('OVERSCAN', 'BIN', 2, 0, b)]))
