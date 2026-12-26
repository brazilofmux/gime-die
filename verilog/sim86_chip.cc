// Test only: the joined 1986 chip (gime86_chip.v as C++ by yosys, included as top.cc) on a small model of the CoCo 3 board, driven by 6809 bus cycles.
// The board: 512K RAM with row and column strobes, the latch for the second byte, two ROMs behind the device select pins, and data wires that keep their level.
// usage: sim ram.bin font.bin rom.bin cart.bin outdir < script. Numbers in hex.
//   W a d   write        R a    read, prints "R address value code"      B a   the same, prints nothing      N n   n cycles at FFFF (the 6809's idle cycle)
//   IL x    the three interrupt inputs       CAP name   record the next whole frame while the script goes on       WAIT   idle until it is recorded
//   TV      also record the composite level, every half crystal clock, as name.tv         TEST x  the TEST pin
//   DUMP name   write the RAM to a file      T    print the crystal clock number and the interrupt pins       LOG 1   print each change of them
#include "top.cc"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#ifndef TOP
#define TOP p_gime86__chip
#endif
typedef cxxrtl_design::TOP Chip;
static std::vector<uint8_t> load(const char *f) { std::ifstream s(f, std::ios::binary); return std::vector<uint8_t>((std::istreambuf_iterator<char>(s)), {}); }
template <size_t N> static void set(cxxrtl::value<N> &v, uint32_t x) { v.data[0] = x; }
struct Board {
    Chip m; std::vector<uint8_t> ram, rom, cart, pic, wave; bool tv = false; std::string out, cap; FILE *log = stdout;
    long half = 0; uint32_t row = 0, col = 0, ras = 1, cas = 1, hs = 0, vs = 0, e = 0, q = 0, pins = 3; uint8_t held = 0, wires = 0;
    void (*at_q)() = 0;                                        // called when Q falls: there the 6809 samples its interrupt pins (sim86_coco.cc)
    uint8_t (*io)(uint32_t) = 0;                               // the PIAs and what the cartridge has at FF40, if there are any (sim86_coco.cc)
    int state = 0; bool logging = false, writing = false, qseen = false; uint8_t wdata = 0;
    void step() {
        set(m.p_ck, half & 1); while (m.eval(), m.commit()) {}
        uint32_t r = m.p_ras__n.data[0], c = m.p_cas__n.data[0], z = m.p_z.data[0];
        if (ras && !r) row = z;
        if (cas && !c) col = z;
        uint32_t a = ((row & 255) | (col & 255) << 8 | (row >> 8 & 1) << 16 | (col >> 8 & 1) << 17) * 2 & (ram.size() - 1);
        uint32_t nq = m.p_q.data[0]; if (nq && !q) qseen = true; if (!nq && q && at_q) at_q(); q = nq;
        // the board's data wires: the processor, the chip, a ROM, or whatever was there
        if (writing && qseen) wires = wdata;
        else if (m.p_d__oe.data[0]) wires = m.p_d__out.data[0];
        else if (m.p_rw.data[0]) { uint32_t s = m.p_s.data[0], ad = m.p_a.data[0] & 0x7fff; if (s == 0) wires = rom[ad]; else if (s == 1) wires = cart[ad]; else if ((s == 2 || s == 6) && io) wires = io(m.p_a.data[0]); }
        set(m.p_d__in, wires);
        if (!c && !m.p_web__n.data[0]) ram[a] = wires;
        if (!c && !m.p_wea__n.data[0]) ram[a + 1] = wires;
        if (!c) held = ram[a + 1];
        set(m.p_ramd, c ? held : ram[a]);
        ras = r; cas = c;
        uint32_t p = m.p_irq__n.data[0] | m.p_firq__n.data[0] << 1;
        if (p != pins && logging) fprintf(log, "PINS %ld %u\n", half / 2, p);
        pins = p;
        if ((half & 3) == 3) {
            uint32_t h = m.p_hs.data[0], v = m.p_vs.data[0];
            if (h && !hs) {                                    // a line begins; a frame begins with the first line in field sync
                if (v && !vs) { if (state == 2) { state = 0; std::ofstream(out + "/" + cap + ".bin", std::ios::binary).write((char *)pic.data(), pic.size());
#ifdef PPM                                                     // cpp/Makefile: a picture that any viewer opens, every line twice
                    std::ofstream f(out + "/" + cap + ".ppm", std::ios::binary); f << "P6 912 " << pic.size() / 912 * 2 << " 255\n";
                    for (size_t i = 0; i < pic.size() * 2; i++) { int c = pic[i / 912 / 2 * 912 + i % 912]; for (int k = 0; k < 3; k++) f.put(((c >> (5 - k) & 1) * 2 + (c >> (2 - k) & 1)) * 85); }
#endif
                    if (tv) std::ofstream(out + "/" + cap + ".tv", std::ios::binary).write((char *)wave.data(), wave.size()); } else if (state == 1) { state = 2; pic.clear(); wave.clear(); } }
                if (state == 2) while (pic.size() % 912) pic.push_back(0);
                vs = v;
            }
            if (state == 2) { uint32_t R = m.p_r.data[0], g = m.p_g.data[0], b = m.p_b.data[0];
                pic.push_back((R >> 1) << 5 | (g >> 1) << 4 | (b >> 1) << 3 | (R & 1) << 2 | (g & 1) << 1 | (b & 1) | m.p_inside.data[0] << 6 | h << 7); }
            hs = h;
        }
        if (state == 2 && tv) wave.push_back(m.p_video.data[0]);
        half++;
    }
    // One processor cycle, from E falling to E falling. The new address comes 3 crystal clocks (105 ns) later, write data when Q rises.
    uint8_t cycle(uint32_t a, bool rd, uint8_t d, uint32_t *code = 0) {
        for (int i = 0; i < 6; i++) step();
        writing = false; set(m.p_a, a); set(m.p_rw, rd); writing = !rd; wdata = d; qseen = false;
        uint8_t last = 0; uint32_t s = 7, was = m.p_e.data[0];
        for (int i = 0; ; i++) {
            if (i > 400) { fprintf(log, "E STANDS STILL\n"); exit(1); }
            last = wires; s = m.p_s.data[0]; step();
            uint32_t now = m.p_e.data[0]; if (was && !now) break; was = now;
        }
        if (code) *code = s;
        return last;
    }
};
#ifndef BOARD_ONLY
int main(int argc, char **argv) {
    static Board b; std::string text; b.ram = load(argv[1]); b.rom = load(argv[3]); b.cart = load(argv[4]); b.out = argv[5]; auto font = load(argv[2]);
    for (int c = 0; c < 1024; c++) for (int k = 0; k < 5; k++) if (font[c] >> k & 1) b.m.p_font.data[(c * 5 + k) / 32] |= 1u << ((c * 5 + k) % 32);
    set(b.m.p_test__pin, 1); set(b.m.p_il, 7); set(b.m.p_a, 0xffff); set(b.m.p_rw, 1); set(b.m.p_rst, 1); for (int i = 0; i < 400; i++) b.step(); set(b.m.p_rst, 0);
    while (!b.m.p_e.data[0]) b.step(); while (b.m.p_e.data[0]) b.step();
    while (std::getline(std::cin, text)) {
        std::istringstream in(text); std::string w; in >> w >> std::hex; uint32_t x = 0, y = 0, code;
        if (w == "W") { in >> x >> y; b.cycle(x, false, y); }
        else if (w == "R") { in >> x; uint8_t v = b.cycle(x, true, 0, &code); fprintf(b.log, "R %04x %02x %u\n", x, v, code); }
        else if (w == "B") { in >> x; b.cycle(x, true, 0); }
        else if (w == "N") { in >> x; while (x--) b.cycle(0xffff, true, 0); }
        else if (w == "IL") { in >> x; set(b.m.p_il, x); }
        else if (w == "CAP") { in >> b.cap; b.state = 1; }
        else if (w == "WAIT") { while (b.state) b.cycle(0xffff, true, 0); }
        else if (w == "DUMP") { std::string n; in >> n; std::ofstream(b.out + "/" + n + ".bin", std::ios::binary).write((char *)b.ram.data(), b.ram.size()); }
        else if (w == "T") fprintf(b.log, "T %ld %u\n", b.half / 2, b.pins);
        else if (w == "TV") b.tv = true;
        else if (w == "TEST") { in >> x; set(b.m.p_test__pin, x); }
        else if (w == "LOG") { in >> x; b.logging = x; }
        else if (!w.empty()) { fprintf(b.log, "UNKNOWN %s\n", w.c_str()); return 1; }
    }
}
#endif
