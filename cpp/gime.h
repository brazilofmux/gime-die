// The GIME (1986 or 1987) as a C++ object: set the input pins, step half a crystal clock, read the output pins.
// The logic behind it is generated from the Verilog that was read from the two dies; see README.md. MIT licence.
//
//     auto g = Gime::make(1986, font);              // font: the 1024 bytes of ../rom/gimecharset.bin
//     g->in.rst = true;  for (int i = 0; i < 400; i++) g->half_clock();  g->in.rst = false;
//     for (;;) { g->half_clock(); ... g->out.ras_n ... g->in.ramd = ...; }
#pragma once
#include <cstdint>
#include <cstdio>
#include <memory>

struct GimeGap { int year, number; const char *kind, *file; int line; const char *text; };    // year 0 = both chips, not modelled at all

struct Gime {
    struct In {                          // all of them must always have a value
        bool rst = false, test = true;   // rst: 1 = reset (the pin is active low). test: high on the CoCo 3 board
        uint16_t a = 0xffff;             // processor address
        bool rw = true;                  // 1 = read
        uint8_t d = 0;                   // the processor's data wires as they are outside: also while the chip itself drives them
        uint8_t il = 7;                  // IL2-IL0 (keyboard, serial, cartridge interrupt), high at rest
        uint8_t ramd = 0;                // RAM data pins
    } in;
    struct Out {
        uint8_t d = 0; bool d_oe = false;                 // data to the processor; valid when d_oe = 1
        bool e = false, q = false, irq_n = true, firq_n = true;
        uint8_t s = 7;                                    // S2-S0: 0 ROM, 1 cartridge, 2 PIAs/IO page, 6 FF40-FF5F, 7 nothing (see gime_devsel.v)
        uint16_t z = 0; bool ras_n = true, cas_n = true;  // Z8-Z0: row (A1-A8, A17), then column (A9-A16, A18)
        bool we0_n = true, we1_n = true;                  // write the even / the odd byte
        uint8_t r = 0, g = 0, b = 0;                      // 0-3 each
        uint8_t composite = 0;                            // 0-7, a level and not volts
        bool hsync_n = true, vsync_n = true;
        bool inside = false;                              // not a pin: 1 = the picture, 0 = the border
    } out;
    long long halves = 0;                                 // half crystal clocks so far. Crystal = 28.63636 MHz; two crystal clocks = one 14.3 MHz dot

    virtual ~Gime() {}
    virtual void half_clock() = 0;
    // Any wire inside, by its place in the Verilog: "ff99", "top.h", "top.line", "top.start_o"... false if there is no such wire. Slow; for looking, not for running.
    virtual bool peek(const char *name, uint32_t &value) = 0;
    virtual void list_wires(FILE *f) = 0;

    static std::unique_ptr<Gime> make(int year, const uint8_t font[1024]);
    static const GimeGap *gaps(int &count);               // what was not read from the dies. The same numbers are in model86/top.cc and model87/top.cc
};
