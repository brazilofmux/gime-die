// Test only: runs gime86_top.v (turned into C++ by yosys, included as top.cc) with a model of the RAM chips and of the board's latch.
// Reads jobs from stdin, one per line: name, register=value ...  Registers in hex. Writes one frame per job to <out>/<name>.bin:
// lines x 912 dots of 14.3 MHz, 6 bits R1 G1 B1 R0 G0 B0, bit 6 = inside the picture, bit 7 = horizontal sync. A line starts when sync rises.
#include "top.cc"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
#ifndef TOP
#define TOP p_gime86__top
#endif
typedef cxxrtl_design::TOP Top;
static std::vector<uint8_t> load(const char *f) { std::ifstream s(f, std::ios::binary); return std::vector<uint8_t>((std::istreambuf_iterator<char>(s)), {}); }
template <size_t N> static void set(cxxrtl::value<N> &v, uint32_t x) { v.data[0] = x; }
int main(int argc, char **argv) {
    std::vector<uint8_t> ram = load(argv[1]), rom = load(argv[2]); std::string out = argv[3], text;
    while (std::getline(std::cin, text)) {
        std::istringstream in(text); std::string name, w; in >> name; if (name.empty()) continue;
        std::map<std::string, uint64_t> reg; std::vector<uint32_t> pal(16);
        while (in >> w) { size_t e = w.find('='); reg[w.substr(0, e)] = strtoull(w.c_str() + e + 1, 0, 16); }
        Top m; auto R = [&](const char *k) { return (uint32_t)reg[k]; };
        set(m.p_coco, R("coco")); set(m.p_bp, R("ff98") >> 7); set(m.p_h50, R("ff98") >> 3 & 1); set(m.p_lpr, R("ff98") & 7);
        set(m.p_ff99, R("ff99")); set(m.p_ff9a, R("ff9a")); set(m.p_ff9c, R("ff9c")); set(m.p_ff9d, R("ff9d")); set(m.p_ff9e, R("ff9e")); set(m.p_ff9f, R("ff9f"));
        set(m.p_ff22, R("ff22") >> 3); set(m.p_v, R("v")); set(m.p_f, R("f")); set(m.p_blink__on, R("blink"));
        for (int i = 0; i < 16; i++) { char k[3] = {'p', "0123456789abcdef"[i]}; int c = reg.count(k) ? (int)reg[k] : reg.count("pal") ? (i * 43 + 7) % 64 : i; for (int b = 0; b < 6; b++) if (c >> b & 1) m.p_palette.data[(i * 6 + b) / 32] |= 1u << ((i * 6 + b) % 32); }
        for (int c = 0; c < 1024; c++) for (int b = 0; b < 5; b++) if (rom[c] >> b & 1) m.p_font.data[(c * 5 + b) / 32] |= 1u << ((c * 5 + b) % 32);
        uint32_t row = 0, col = 0, ras = 1, cas = 1, hs = 0, vs = 0; uint8_t held = 0; long n = 0; int frames = 0, dots = 0; bool on = false;
        std::vector<uint8_t> pic; uint32_t base = R("base");
        set(m.p_rst, 1); set(m.p_test__pin, 1);
        for (long half = 0; half < 5000000; half++) {
            if (half == 400) set(m.p_rst, 0);
            set(m.p_ck, half & 1); while (m.eval(), m.commit()) {} n++;
            uint32_t r = m.p_ras__n.data[0], c = m.p_cas__n.data[0], z = m.p_z.data[0];
            if (ras && !r) row = z;
            if (cas && !c) col = z;
            uint32_t a = (row & 255) | (col & 255) << 8 | (row >> 8 & 1) << 16 | (col >> 8 & 1) << 17;    // A1-A8, A9-A16, A17, A18
            if (!c) held = ram[(a * 2 + 1) & (ram.size() - 1)];
            set(m.p_ramd, c ? held : ram[(a * 2) & (ram.size() - 1)]);
            ras = r; cas = c;
            if ((half & 3) == 3) {
                uint32_t h = m.p_hs.data[0], v = m.p_vs.data[0];
                if (v && !vs) { frames++; }
                if (h && !hs && frames >= 1) { if (frames >= 2 && !on) { on = true; } if (frames == 3 && !(vs && 0)) { break; } dots = 0; }
                if (on) {
                    if (h && !hs) while (pic.size() % 912) pic.push_back(0);
                    uint32_t rr = m.p_r.data[0], g = m.p_g.data[0], b = m.p_b.data[0];
                    pic.push_back((rr >> 1) << 5 | (g >> 1) << 4 | (b >> 1) << 3 | (rr & 1) << 2 | (g & 1) << 1 | (b & 1) | m.p_inside.data[0] << 6 | h << 7);
                    dots++;
                }
                hs = h; vs = v;
            }
        }
        std::ofstream(out + "/" + name + ".bin", std::ios::binary).write((char *)pic.data(), pic.size());
        printf("%s: %zu dots, %zu lines\n", name.c_str(), pic.size(), pic.size() / 912); fflush(stdout);
    }
}
