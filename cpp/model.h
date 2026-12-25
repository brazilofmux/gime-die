// Between the generated class and Gime (gime.h). Included by gime86.cc and gime87.cc after the model.
#include "gime.h"
#include <cstring>
#include <string>
template <class Chip> struct GimeModel : Gime {
    Chip m; cxxrtl::debug_items items; bool listed = false;
    template <size_t N> static void set(cxxrtl::value<N> &v, uint32_t x) { v.data[0] = x; }
    explicit GimeModel(const uint8_t *font) {
        for (int c = 0; c < 1279; c++) for (int k = 0; k < 5; k++) if (c < 1024 && font[c] >> k & 1) m.p_font.data[(c * 5 + k) / 32] |= 1u << ((c * 5 + k) % 32);
    }
    void half_clock() override {
        set(m.p_rst, in.rst); set(m.p_test__pin, in.test); set(m.p_a, in.a); set(m.p_rw, in.rw); set(m.p_d__in, in.d); set(m.p_il, in.il & 7); set(m.p_ramd, in.ramd);
        set(m.p_ck, halves & 1);
        while (m.eval(), m.commit()) {}                    // until nothing moves any more
        out.d = m.p_d__out.data[0]; out.d_oe = m.p_d__oe.data[0]; out.e = m.p_e.data[0]; out.q = m.p_q.data[0]; out.irq_n = m.p_irq__n.data[0]; out.firq_n = m.p_firq__n.data[0];
        out.s = m.p_s.data[0]; out.z = m.p_z.data[0]; out.ras_n = m.p_ras__n.data[0]; out.cas_n = m.p_cas__n.data[0]; out.we0_n = m.p_web__n.data[0]; out.we1_n = m.p_wea__n.data[0];
        out.r = m.p_r.data[0]; out.g = m.p_g.data[0]; out.b = m.p_b.data[0]; out.composite = m.p_video.data[0];
        out.hsync_n = m.p_hsync__n.data[0]; out.vsync_n = m.p_vsync__n.data[0]; out.inside = m.p_inside.data[0]; halves++;
    }
    void list() { if (!listed) { m.debug_info(&items, nullptr, ""); listed = true; } }
    bool peek(const char *name, uint32_t &value) override {
        list(); std::string n(name); for (char &c : n) if (c == '.') c = ' ';
        auto i = items.table.find(n); if (i == items.table.end()) return false;
        cxxrtl::debug_item &d = i->second[0]; if (d.outline) d.outline->eval();
        value = d.curr[0]; return true;
    }
    void list_wires(FILE *f) override {
        list(); for (auto &i : items.table) { std::string n = i.first; for (char &c : n) if (c == ' ') c = '.'; fprintf(f, "%s (%zu)\n", n.c_str(), i.second[0].width); }
    }
};
