// Test only: a CoCo 3 around the joined 1986 chip: the board of sim86_chip.cc, a 6809 (written for this from the documented instruction set and cycle
// counts, one bus cycle at a time), the two PIAs as far as BASIC needs them, and a keyboard. The ROM is not part of this project: bring your own.
// usage: sim rom.bin font.bin outdir seconds [keys] < /dev/null     keys: text to type, \n = ENTER, typed from second `from` (default 2.5) on
#define BOARD_ONLY
#include "sim86_chip.cc"
static Board b; static long cycles = 0;
struct Pia { uint8_t ddr[2] = {0, 0}, out[2] = {0, 0}, cr[2] = {0, 0}; bool flag[2] = {false, false}; };
static Pia pia[2]; static int key_row = -1, key_col = -1; static bool key_shift = false;
static uint8_t inputs(int p, int side) {
    if (p == 0 && side == 0) {                                 // keyboard rows, pulled low through a pressed key by a column that is low
        uint8_t v = 0x7f, c = pia[0].out[1] | ~pia[0].ddr[1];
        if (key_row >= 0 && !(c >> key_col & 1)) v &= ~(1 << key_row);
        if (key_shift && !(c >> 7 & 1)) v &= ~(1 << 6);
        return v;                                              // bit 7: joystick comparator, 0
    }
    return p == 1 && side == 1 ? 0x07 : 0xff;
}
static uint8_t piaread(uint32_t a) {
    int p = a >> 5 & 1, side = a >> 1 & 1; Pia &q = pia[p];
    if (a & 1) return (q.cr[side] & 0x3f) | q.flag[side] << 7;
    if (!(q.cr[side] & 4)) return q.ddr[side];
    return (q.out[side] & q.ddr[side]) | (inputs(p, side) & ~q.ddr[side]);
}
static void piadone(uint32_t a, bool rd, uint8_t d) {
    if ((a & 0xffd0) != 0xff00) return;
    int p = a >> 5 & 1, side = a >> 1 & 1; Pia &q = pia[p];
    if (rd) { if (!(a & 1) && q.cr[side] & 4) q.flag[side] = false; }
    else if (a & 1) q.cr[side] = d & 0x3f; else if (q.cr[side] & 4) q.out[side] = d; else q.ddr[side] = d;
}
static uint32_t hs_was = 1, vs_was = 1;
static uint8_t bus(uint32_t a, bool rd, uint8_t d = 0) {
    uint8_t v = b.cycle(a & 0xffff, rd, d); cycles++; piadone(a & 0xffff, rd, d);
    uint32_t h = b.m.p_hsync__n.data[0], s = b.m.p_vsync__n.data[0];
    if (h != hs_was && h == (pia[0].cr[0] >> 1 & 1)) pia[0].flag[0] = true;    // CA1 = horizontal, CB1 = field sync
    if (s != vs_was && s == (pia[0].cr[1] >> 1 & 1)) pia[0].flag[1] = true;
    hs_was = h; vs_was = s; return v;
}
static bool irq() { return !b.m.p_irq__n.data[0] || (pia[0].flag[0] && pia[0].cr[0] & 1) || (pia[0].flag[1] && pia[0].cr[1] & 1); }
static bool firq() { return !b.m.p_firq__n.data[0] || (pia[1].flag[0] && pia[1].cr[0] & 1) || (pia[1].flag[1] && pia[1].cr[1] & 1); }

// ---- the 6809
enum { C = 1, V = 2, Z = 4, N = 8, I = 16, H = 32, F = 64, E = 128 };
static uint8_t A, B, DP, CC; static uint16_t X, Y, U, S, PC;
static uint8_t rd(uint16_t a) { return bus(a, true); }
static void wr(uint16_t a, uint8_t v) { bus(a, false, v); }
static void idle(int n = 1) { while (n--) bus(0xffff, true); }
static uint8_t f8() { return rd(PC++); }
static uint16_t f16() { uint16_t h = f8(); return h << 8 | f8(); }
static uint16_t rd16(uint16_t a) { uint16_t h = rd(a); return h << 8 | rd(a + 1); }
static void flag(int f, bool on) { if (on) CC |= f; else CC &= ~f; }
static uint16_t D() { return A << 8 | B; }
static void setD(uint16_t v) { A = v >> 8; B = v; }
static void nz8(uint8_t v) { flag(N, v & 0x80); flag(Z, !v); }
static void nz16(uint16_t v) { flag(N, v & 0x8000); flag(Z, !v); }
static uint8_t add8(uint8_t a, uint8_t m, int c) { int r = a + m + c; flag(H, (a ^ m ^ r) & 16); flag(V, (a ^ r) & (m ^ r) & 128); flag(C, r & 256); nz8(r); return r; }
static uint8_t sub8(uint8_t a, uint8_t m, int c) { int r = a - m - c; flag(V, (a ^ m) & (a ^ r) & 128); flag(C, r & 256); nz8(r); return r; }
static uint16_t add16(uint16_t a, uint16_t m) { int r = a + m; flag(V, (a ^ r) & (m ^ r) & 0x8000); flag(C, r & 0x10000); nz16(r); return r; }
static uint16_t sub16(uint16_t a, uint16_t m) { int r = a - m; flag(V, (a ^ m) & (a ^ r) & 0x8000); flag(C, r & 0x10000); nz16(r); return r; }
static uint16_t indexed() {
    uint8_t p = f8(); uint16_t *R[4] = {&X, &Y, &U, &S}, &r = *R[p >> 5 & 3], ea = 0; bool ind = p & 0x10;
    if (!(p & 0x80)) { ea = r + ((p & 0x1f) ^ 0x10) - 0x10; rd(PC); idle(); return ea; }
    switch (p & 15) {
    case 0: ea = r; r += 1; rd(PC); idle(2); break;
    case 1: ea = r; r += 2; rd(PC); idle(3); break;
    case 2: r -= 1; ea = r; rd(PC); idle(2); break;
    case 3: r -= 2; ea = r; rd(PC); idle(3); break;
    case 4: ea = r; rd(PC); break;
    case 5: ea = r + (int8_t)B; rd(PC); idle(); break;
    case 6: ea = r + (int8_t)A; rd(PC); idle(); break;
    case 8: { int8_t o = f8(); ea = r + o; idle(); break; }
    case 9: { uint16_t o = f16(); ea = r + o; idle(3); break; }
    case 11: ea = r + D(); rd(PC); idle(4); break;
    case 12: { int8_t o = f8(); ea = PC + o; idle(); break; }
    case 13: { uint16_t o = f16(); ea = PC + o; idle(4); break; }
    case 15: ea = f16(); idle(); break;
    default: fprintf(stderr, "bad index byte %02x at %04x\n", p, PC); exit(2);
    }
    if (ind) { ea = rd16(ea); idle(); }
    return ea;
}
static uint16_t address(int mode) {                            // 1 direct, 2 indexed, 3 extended
    if (mode == 1) { uint16_t a = DP << 8 | f8(); idle(); return a; }
    if (mode == 2) return indexed();
    uint16_t a = f16(); idle(); return a;
}
static void push8(uint16_t &s, uint8_t v) { wr(--s, v); }
static void push16(uint16_t &s, uint16_t v) { push8(s, v); push8(s, v >> 8); }
static uint8_t pull8(uint16_t &s) { return rd(s++); }
static uint16_t pull16(uint16_t &s) { uint16_t h = pull8(s); return h << 8 | pull8(s); }
static void push(uint16_t &s, uint16_t other, uint8_t m) {
    if (m & 128) push16(s, PC); if (m & 64) push16(s, other); if (m & 32) push16(s, Y); if (m & 16) push16(s, X);
    if (m & 8) push8(s, DP); if (m & 4) push8(s, B); if (m & 2) push8(s, A); if (m & 1) push8(s, CC);
}
static void pull(uint16_t &s, uint16_t &other, uint8_t m) {
    if (m & 1) CC = pull8(s); if (m & 2) A = pull8(s); if (m & 4) B = pull8(s); if (m & 8) DP = pull8(s);
    if (m & 16) X = pull16(s); if (m & 32) Y = pull16(s); if (m & 64) other = pull16(s); if (m & 128) PC = pull16(s);
}
static void vector(uint16_t v) { idle(); PC = rd16(v); idle(); }
static bool cond(int c) {
    bool n = CC & N, z = CC & Z, v = CC & V, k = CC & C, r;
    switch (c >> 1) { case 0: r = true; break; case 1: r = !(k || z); break; case 2: r = !k; break; case 3: r = !z; break;
        case 4: r = !v; break; case 5: r = !n; break; case 6: r = n == v; break; default: r = !z && n == v; }
    return c & 1 ? !r : r;
}
static uint16_t getr(int r) { switch (r) { case 0: return D(); case 1: return X; case 2: return Y; case 3: return U; case 4: return S; case 5: return PC;
    case 8: return 0xff00 | A; case 9: return 0xff00 | B; case 10: return 0xff00 | CC; case 11: return 0xff00 | DP; } return 0xffff; }
static void setr(int r, uint16_t v) { switch (r) { case 0: setD(v); break; case 1: X = v; break; case 2: Y = v; break; case 3: U = v; break; case 4: S = v; break;
    case 5: PC = v; break; case 8: A = v; break; case 9: B = v; break; case 10: CC = v; break; case 11: DP = v; } }
static uint8_t modify(int op, uint8_t m) {                     // the read-modify-write group, also on A and B
    uint8_t r; int c = CC & C;
    switch (op) {
    case 0: return sub8(0, m, 0);
    case 3: r = ~m; nz8(r); flag(V, 0); flag(C, 1); return r;
    case 4: flag(C, m & 1); r = m >> 1; nz8(r); return r;
    case 6: flag(C, m & 1); r = m >> 1 | c << 7; nz8(r); return r;
    case 7: flag(C, m & 1); r = m >> 1 | (m & 128); nz8(r); return r;
    case 8: r = m << 1; flag(C, m & 128); flag(V, (m ^ r) & 128); nz8(r); return r;
    case 9: r = m << 1 | c; flag(C, m & 128); flag(V, (m ^ r) & 128); nz8(r); return r;
    case 10: r = m - 1; flag(V, m == 128); nz8(r); return r;
    case 12: r = m + 1; flag(V, m == 127); nz8(r); return r;
    case 13: nz8(m); flag(V, 0); return m;
    case 15: nz8(0); flag(V, 0); flag(C, 0); return 0;
    }
    fprintf(stderr, "bad opcode near %04x\n", PC); exit(2);
}
static void arith(uint8_t op) {                                // 80-FF without the 16-bit ones
    int mode = op >> 4 & 3, k = op & 15; uint8_t &r = op & 64 ? B : A;
    if (k == 7) { uint16_t a = address(mode); wr(a, r); nz8(r); flag(V, 0); return; }
    uint8_t m = mode ? rd(address(mode)) : f8();
    switch (k) {
    case 0: r = sub8(r, m, 0); break; case 1: sub8(r, m, 0); break; case 2: r = sub8(r, m, CC & C); break;
    case 4: r &= m; nz8(r); flag(V, 0); break; case 5: nz8(r & m); flag(V, 0); break; case 6: r = m; nz8(r); flag(V, 0); break;
    case 8: r ^= m; nz8(r); flag(V, 0); break; case 9: r = add8(r, m, CC & C); break; case 10: r |= m; nz8(r); flag(V, 0); break; case 11: r = add8(r, m, 0); break;
    }
}
static uint16_t m16(int mode) { return mode ? rd16(address(mode)) : f16(); }
static void load16(uint16_t &r, int mode) { r = m16(mode); nz16(r); flag(V, 0); }
static void store16(uint16_t r, int mode) { uint16_t a = address(mode); wr(a, r >> 8); wr(a + 1, r); nz16(r); flag(V, 0); }
static void interrupt(bool all, uint16_t vec, int set) {
    idle(2); flag(E, all); push(S, U, all ? 0xff : 0x81); CC |= set; vector(vec);
}
static long insns = 0; static FILE *trace = 0;
static void insn() {
    insns++;
    if (firq() && !(CC & F)) { rd(PC); interrupt(false, 0xfff6, F | I); return; }
    if (irq() && !(CC & I)) { rd(PC); interrupt(true, 0xfff8, I); return; }
    if (trace) fprintf(trace, "%04x A%02x B%02x X%04x Y%04x U%04x S%04x CC%02x\n", PC, A, B, X, Y, U, S, CC);
    uint8_t op = f8(); int page = 0; while (op == 0x10 || op == 0x11) { if (!page) page = op; op = f8(); }
    int mode = op >> 4 & 3;
    if (page) {
        if (page == 0x10 && op >= 0x21 && op <= 0x2f) { uint16_t o = f16(); idle(); if (cond(op & 15)) { PC += o; idle(); } return; }
        if (op == 0x3f) { rd(PC); idle(); flag(E, 1); push(S, U, 0xff); vector(page == 0x10 ? 0xfff4 : 0xfff2); return; }
        uint16_t &r = page == 0x10 ? Y : U;
        switch (op) {
        case 0x83: case 0x93: case 0xa3: case 0xb3: { uint16_t m = m16(mode); idle(); sub16(page == 0x10 ? D() : U, m); return; }
        case 0x8c: case 0x9c: case 0xac: case 0xbc: { uint16_t m = m16(mode); idle(); sub16(page == 0x10 ? Y : S, m); return; }
        case 0x8e: case 0x9e: case 0xae: case 0xbe: if (page == 0x10) { load16(r, mode); return; } break;
        case 0x9f: case 0xaf: case 0xbf: if (page == 0x10) { store16(Y, mode); return; } break;
        case 0xce: case 0xde: case 0xee: case 0xfe: if (page == 0x10) { load16(S, mode); return; } break;
        case 0xdf: case 0xef: case 0xff: if (page == 0x10) { store16(S, mode); return; } break;
        }
        fprintf(stderr, "bad opcode %02x %02x near %04x\n", page, op, PC); exit(2);
    }
    if (op < 0x10 || (op >= 0x60 && op < 0x80)) {
        int m = op < 0x10 ? 1 : op < 0x70 ? 2 : 3, k = op & 15; uint16_t a = address(m);
        if (k == 14) { PC = a; return; }
        uint8_t v = rd(a), r = modify(k, v); idle(); if (k == 13) idle(); else wr(a, r); return;
    }
    if (op >= 0x40 && op < 0x60) { uint8_t &r = op & 16 ? B : A; rd(PC); r = modify(op & 15, r); return; }
    if (op >= 0x20 && op < 0x30) { int8_t o = f8(); idle(); if (cond(op & 15)) PC += o; return; }
    if (op >= 0x80) {
        int k = op & 15; bool hi = op & 64;
        if (k == 3) { uint16_t m = m16(mode); idle(); setD(hi ? add16(D(), m) : sub16(D(), m)); return; }
        if (k == 12) { if (hi) { setD(m16(mode)); nz16(D()); flag(V, 0); } else { uint16_t m = m16(mode); idle(); sub16(X, m); } return; }
        if (k == 13) {
            if (hi) { if (mode) { store16(D(), mode); return; } }
            else if (!mode) { int8_t o = f8(); idle(); rd(PC + o); idle(); push16(S, PC); PC += o; return; }
            else { uint16_t a = address(mode); rd(a); idle(); push16(S, PC); PC = a; return; }
        }
        if (k == 14) { load16(hi ? U : X, mode); return; }
        if (k == 15 && mode) { store16(hi ? U : X, mode); return; }
        if (k == 7 && !mode) { fprintf(stderr, "bad opcode %02x near %04x\n", op, PC); exit(2); }
        arith(op); return;
    }
    switch (op) {
    case 0x12: rd(PC); return;
    case 0x13: rd(PC); while (!irq() && !firq()) idle(); idle(); return;
    case 0x16: { uint16_t o = f16(); idle(2); PC += o; return; }
    case 0x17: { uint16_t o = f16(); idle(3); rd(PC + o); push16(S, PC); PC += o; idle(); return; }
    case 0x19: { rd(PC); int c = 0, l = A & 15, h = A >> 4; if (l > 9 || CC & H) c = 6; if (h > 9 || CC & C || (h > 8 && l > 9)) c |= 0x60; int r = A + c; if (r & 256) CC |= C; A = r; nz8(A); return; }
    case 0x1a: { uint8_t m = f8(); idle(); CC |= m; return; }
    case 0x1c: { uint8_t m = f8(); idle(); CC &= m; return; }
    case 0x1d: rd(PC); A = B & 128 ? 0xff : 0; nz16(D()); return;
    case 0x1e: { uint8_t p = f8(); idle(6); uint16_t x = getr(p >> 4), y = getr(p & 15); setr(p >> 4, y); setr(p & 15, x); return; }
    case 0x1f: { uint8_t p = f8(); idle(4); setr(p & 15, getr(p >> 4)); return; }
    case 0x30: X = indexed(); idle(); flag(Z, !X); return;
    case 0x31: Y = indexed(); idle(); flag(Z, !Y); return;
    case 0x32: { uint16_t a = indexed(); idle(); S = a; return; }
    case 0x33: { uint16_t a = indexed(); idle(); U = a; return; }
    case 0x34: { uint8_t m = f8(); idle(2); rd(S); push(S, U, m); return; }
    case 0x35: { uint8_t m = f8(); idle(2); pull(S, U, m); rd(S); return; }
    case 0x36: { uint8_t m = f8(); idle(2); rd(U); push(U, S, m); return; }
    case 0x37: { uint8_t m = f8(); idle(2); pull(U, S, m); rd(U); return; }
    case 0x39: rd(PC); PC = pull16(S); idle(); return;
    case 0x3a: rd(PC); idle(); X += B; return;
    case 0x3b: rd(PC); CC = pull8(S); pull(S, U, CC & E ? 0xfe : 0x80); rd(S); return;
    case 0x3c: { uint8_t m = f8(); rd(PC); idle(); CC &= m; flag(E, 1); push(S, U, 0xff);
        while (!(irq() && !(CC & I)) && !(firq() && !(CC & F))) idle();
        bool f = firq() && !(CC & F); CC |= f ? F | I : I; vector(f ? 0xfff6 : 0xfff8); return; }
    case 0x3d: { rd(PC); idle(9); uint16_t r = A * B; setD(r); flag(Z, !r); flag(C, r & 128); return; }
    case 0x3f: rd(PC); idle(); flag(E, 1); push(S, U, 0xff); CC |= I | F; vector(0xfffa); return;
    }
    fprintf(stderr, "bad opcode %02x near %04x\n", op, PC); exit(2);
}
static void key(char c) {                                      // the CoCo 3 matrix: row = PIA 0 side A bit, column = side B bit
    key_row = -1; key_shift = false; if (!c) return;
    static const char *plain = "@ABCDEFGHIJKLMNOPQRSTUVWXYZ\1\2\3\4 0123456789:;,-./\n"; static const char *shifted = "!\"#$%&'()*+<=>?"; static const char *base = "123456789:;,-./";
    if (const char *s = strchr(shifted, c)) { key_shift = true; c = base[s - shifted]; }
    if (c >= 'a' && c <= 'z') c -= 32;
    if (const char *p = strchr(plain, c)) { int n = p - plain; key_row = n >> 3; key_col = n & 7; }
}
#ifndef CPU_ONLY
int main(int argc, char **argv) {
    b.rom = load(argv[1]); auto font = load(argv[2]); b.out = argv[3]; double until = atof(argv[4]); std::string keys = argc > 5 ? argv[5] : ""; double from = argc > 6 ? atof(argv[6]) : 2.5;
    if (b.rom.size() != 32768) { fprintf(stderr, "the ROM must have 32768 bytes\n"); return 1; }
    b.cart.assign(32768, 0xff); b.ram.assign(1 << 19, 0); b.io = piaread;
    for (size_t i = 0; i < b.ram.size(); i++) b.ram[i] = i >> 7 & 1 ? 0xff : 0;      // what DRAM often shows at power-on; BASIC must not depend on it
    for (int c = 0; c < 1024; c++) for (int k = 0; k < 5; k++) if (font[c] >> k & 1) b.m.p_font.data[(c * 5 + k) / 32] |= 1u << ((c * 5 + k) % 32);
    b.tv = getenv("TV"); set(b.m.p_test__pin, 1); set(b.m.p_il, 7); set(b.m.p_a, 0xffff); set(b.m.p_rw, 1); set(b.m.p_rst, 1); for (int i = 0; i < 400; i++) b.step(); set(b.m.p_rst, 0);
    while (!b.m.p_e.data[0]) b.step(); while (b.m.p_e.data[0]) b.step();
    if (getenv("TRACE")) trace = fopen(getenv("TRACE"), "w");
    CC = I | F; DP = 0; idle(2); PC = rd16(0xfffe); idle(); printf("reset vector %04x\n", PC); fflush(stdout);
    int shots = 0; double next = 0.25;
    while (b.half / 57272727.0 < until) {
        insn(); double t = b.half / 57272727.0;
        long k = (t - from) / 0.07; key(t >= from && k < (long)keys.size() && t - from - k * 0.07 < 0.035 ? keys[k] : 0);
        if (t >= next && !b.state) { char n[32]; sprintf(n, "s%03d", shots++); b.cap = n; b.state = 1; printf("%s %.2f s, PC %04x, %ld instructions, %ld bus cycles\n", n, t, PC, insns, cycles); fflush(stdout); next = t + 0.25; }
    }
    std::ofstream(b.out + "/ram.bin", std::ios::binary).write((char *)b.ram.data(), b.ram.size());
}
#endif
