// A GIME with 512K of RAM on it and nothing else, driven by a script of processor bus cycles. No ROM needed.
// usage: gimerun 86|87 [-font file] script.txt     (- = standard input)          gimerun gaps          gimerun 86 wires
// Addresses, data and register values in hex; counts, lines and dots in decimal. # starts a comment.
//   W a d ...      write; more data go to the next addresses          R a          read and print
//   N n            n idle cycles                                      SLOW / FAST  the processor speed (writes FFD8 / FFD9)
//   POKE p d ...   straight into the RAM, physical address            FILL p n d   n bytes        LOAD p file
//   FRAME x.ppm    save the next whole frame, while the script goes on          WAIT   idle until it is saved
//   UNTIL y x      idle until the beam is at line y, dot x, or just after       BEAM   print where it is
//   WATCH name     print every change of a wire inside ("ff9a", "top.line") or of RGB, with the beam       UNWATCH
//   PEEK name      print one now                                      IL n         the interrupt inputs (7 = rest)
// Beam: line 0 is the first of vertical sync, dot 0 the start of horizontal sync, 912 dots of 14.3 MHz to a line. The same numbers as in the saved
// picture, which has every line twice. A CPU cycle is 16 dots, or 8 when fast: "UNTIL" can only be as fine as that. WATCH prints the exact dot.
#include "gime.h"
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>
#include <string>
#include <vector>
struct Board {
    std::unique_ptr<Gime> g; std::vector<uint8_t> ram = std::vector<uint8_t>(1 << 19), pic; std::string file; int state = 0;
    int line = -1, dot = 0; bool ras = true, cas = true, hs = false, vs = false, writing = false, qseen = false, wasq = false; uint32_t row = 0, col = 0; uint8_t wires = 0, held = 0, wdata = 0;
    struct Watch { std::string name; uint32_t last; bool rgb; }; std::vector<Watch> watch;
    uint32_t value(const Watch &w) { uint32_t v = 0; if (w.rgb) return g->out.r << 8 | g->out.g << 4 | g->out.b; g->peek(w.name.c_str(), v); return v; }
    void step() {
        g->half_clock(); auto &o = g->out;
        if (ras && !o.ras_n) row = o.z;
        if (cas && !o.cas_n) col = o.z;
        ras = o.ras_n; cas = o.cas_n;
        uint32_t a = ((row & 255) | (col & 255) << 8 | (row >> 8 & 1) << 16 | (col >> 8 & 1) << 17) * 2;
        if (o.q && !wasq) qseen = true; wasq = o.q;
        if (writing && qseen) wires = wdata; else if (o.d_oe) wires = o.d;      // otherwise the wires keep their level
        g->in.d = wires;
        if (!cas && !o.we0_n) ram[a] = wires;
        if (!cas && !o.we1_n) ram[a + 1] = wires;
        if (!cas) held = ram[a + 1];
        g->in.ramd = cas ? held : ram[a];                                       // the even byte while CAS is low, then the odd one from the board's latch
        if (g->halves & 3) return;                                              // from here on once per dot
        bool h = !o.hsync_n, v = !o.vsync_n; dot++;
        if (h && !hs) {
            dot = 0; line++;
            if (v && !vs) { line = 0; if (state == 2) save(); else if (state == 1) { state = 2; pic.clear(); } }
            vs = v;
        }
        hs = h;
        if (state == 2) for (int c : {o.r, o.g, o.b}) pic.push_back(c * 85);
        for (auto &w : watch) { uint32_t x = value(w); if (x != w.last) { printf("line %3d dot %3d  %s %x -> %x\n", line, dot, w.name.c_str(), w.last, x); w.last = x; } }
    }
    void save() {
        size_t n = pic.size() / 2736; std::ofstream f(file, std::ios::binary); f << "P6 912 " << 2 * n << " 255\n"; state = 0;
        for (size_t i = 0; i < 2 * n; i++) f.write((char *)&pic[i / 2 * 2736], 2736);
        printf("%s: %zu lines\n", file.c_str(), n);
    }
    // One processor cycle, from E falling to E falling. The new address comes 3 crystal clocks (105 ns) after that, write data when Q rises.
    uint8_t cycle(uint16_t a, bool read, uint8_t d = 0) {
        for (int i = 0; i < 6; i++) step();
        g->in.a = a; g->in.rw = read; writing = !read; wdata = d; qseen = false; uint8_t last = 0;
        for (bool was = g->out.e;;) { last = wires; step(); bool now = g->out.e; if (was && !now) return last; was = now; }
    }
};
static std::vector<uint8_t> load(const std::string &f) {
    std::ifstream s(f, std::ios::binary); if (!s) { fprintf(stderr, "cannot read %s\n", f.c_str()); exit(1); }
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(s)), {});
}
int main(int argc, char **argv) {
    std::string font = "../rom/gimecharset.bin", script; std::vector<std::string> args(argv + 1, argv + argc);
    if (args.size() == 1 && args[0] == "gaps") { int n; const GimeGap *t = Gime::gaps(n); for (int i = 0; i < n; i++) if (t[i].year) printf("%d GAP %-2d %-8s %s:%d: %s\n", t[i].year, t[i].number, t[i].kind, t[i].file, t[i].line, t[i].text); else printf("both %s: %s\n", t[i].kind, t[i].text); return 0; }
    for (size_t i = 1; i < args.size(); i++) if (args[i] == "-font" && i + 1 < args.size()) font = args[++i]; else script = args[i];
    if (script.empty() || (args[0] != "86" && args[0] != "87")) { fprintf(stderr, "usage: gimerun 86|87 [-font file] script.txt | gimerun gaps | gimerun 86 wires\n"); return 1; }
    auto f = load(font); if (f.size() != 1024) { fprintf(stderr, "the font must have 1024 bytes\n"); return 1; }
    Board b; b.g = Gime::make(atoi(args[0].c_str()), f.data()); if (script == "wires") { b.g->list_wires(stdout); return 0; }
    b.g->in.rst = true; for (int i = 0; i < 400; i++) b.step(); b.g->in.rst = false;
    while (!b.g->out.e) b.step(); while (b.g->out.e) b.step();
    std::ifstream s; if (script != "-") { s.open(script); if (!s) { fprintf(stderr, "cannot read %s\n", script.c_str()); return 1; } }
    std::istream &in = script == "-" ? std::cin : s; std::string text; int number = 0;
    while (std::getline(in, text)) {
        number++; std::istringstream t(text.substr(0, text.find('#'))); std::string w, n; if (!(t >> w)) continue; uint32_t a = 0, d = 0; int y = 0, x = 0; bool ok = true;
        if (w == "W") { ok = (bool)(t >> std::hex >> a); while (t >> d) b.cycle(a++, false, d); }
        else if (w == "R") { ok = (bool)(t >> std::hex >> a); uint8_t v = b.cycle(a, true); printf("%04x = %02x\n", a, v); }
        else if (w == "N") { ok = (bool)(t >> y); while (y-- > 0) b.cycle(0xffff, true); }
        else if (w == "SLOW") b.cycle(0xffd8, false); else if (w == "FAST") b.cycle(0xffd9, false);
        else if (w == "POKE") { ok = (bool)(t >> std::hex >> a); while (t >> d) b.ram[a++ & 0x7ffff] = d; }
        else if (w == "FILL") { ok = (bool)(t >> std::hex >> a >> std::dec >> y >> std::hex >> d); while (y-- > 0) b.ram[a++ & 0x7ffff] = d; }
        else if (w == "LOAD") { ok = (bool)(t >> std::hex >> a >> n); if (ok) for (uint8_t c : load(n)) b.ram[a++ & 0x7ffff] = c; }
        else if (w == "FRAME") { ok = (bool)(t >> b.file); b.state = 1; }
        else if (w == "WAIT") while (b.state) b.cycle(0xffff, true);
        else if (w == "UNTIL") {                                                 // the point, then the first cycle that ends at or after it
            ok = (bool)(t >> y >> x) && y >= 0 && y < 262 && x >= 0 && x < 912; long long give_up = b.g->halves + 4 * 912 * 700;
            for (bool there = false, before; ok && !there && b.g->halves < give_up;) { before = b.line != y || b.dot < x; b.cycle(0xffff, true); there = before && b.line == y && b.dot >= x; }
        }
        else if (w == "BEAM") printf("line %d dot %d\n", b.line, b.dot);
        else if (w == "WATCH" || w == "PEEK") {
            ok = (bool)(t >> n); if (ok) { Board::Watch q{n, 0, n == "RGB"}; if (!q.rgb && !b.g->peek(n.c_str(), a)) { fprintf(stderr, "line %d: no wire %s; see: gimerun %s wires\n", number, n.c_str(), args[0].c_str()); return 1; }
                q.last = b.value(q); if (w == "PEEK") printf("%s = %x\n", n.c_str(), q.last); else b.watch.push_back(q); }
        }
        else if (w == "UNWATCH") b.watch.clear();
        else if (w == "IL") { ok = (bool)(t >> y); b.g->in.il = y; }
        else ok = false;
        if (!ok) { fprintf(stderr, "line %d not understood: %s\n", number, text.c_str()); return 1; }
        fflush(stdout);
    }
    return 0;
}
