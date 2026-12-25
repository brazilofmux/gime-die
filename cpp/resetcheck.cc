// Holds RESET down and counts what the RAM still gets: with TEST high (a CoCo 3) RAS and CAS go on, with TEST low the divider stands still. Used by check_cpp.py.
#include "gime.h"
#include <cstdio>
#include <memory>
int main() {
    int bad = 0;
    for (int year : {86, 87}) for (int test : {1, 0}) {
        static const uint8_t font[1024] = {}; auto g = Gime::make(year, font); g->in.test = test; g->in.rst = true; int ras = 0, cas = 0;
        for (int i = 0; i < 400; i++) g->half_clock();
        for (int i = 0; i < 3200; i++) { bool r = g->out.ras_n, c = g->out.cas_n; g->half_clock(); ras += r && !g->out.ras_n; cas += c && !g->out.cas_n; }
        bool ok = test ? ras >= 100 && cas == ras : !ras && !cas; bad += !ok;
        printf("19%d, RESET held for 1600 crystal clocks, TEST %s: %d RAS, %d CAS%s\n", year, test ? "high" : "low", ras, cas, ok ? "" : "  WRONG");
    }
    return bad != 0;
}
