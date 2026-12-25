// 1986 GIME, both halves joined: crystal, reset and the processor's pins in; RAM pins, data pins, E, Q, interrupts, device select, R G B and sync out.
// The logic is in the modules, each read from the die on its own. This file holds only the wires and the storage between them.
// check_chip86.py drives it with 6809 bus cycles only (sim86_chip.cc) and compares it with the documented CoCo 3.
//
// NOT READ, so that it can run:
//  - what the palette, the mapper registers and the clock divider hold when the power comes on (here 0). RESET does not touch them. It clears every
//    register below: gime_reset.v;
//  - a data wire that nothing drives keeps its level. That is a property of the wires, not a gate (NOTES: "EMPTY REGISTERS"). See `bus`;
//  - who wins on D0-D7 when the processor writes to RAM and the RAM latches drive too: here the pins. It changes nothing outside;
//  - what is listed as NOT READ in gime86_top.v.
// test_pin is high on the CoCo 3 board. Low: S0-S2 carry the composite level, and FF91 bits 1 and 2 can be set.
module gime86_hold #(parameter W = 6) (input en, input [W-1:0] d, output reg [W-1:0] q);   // open while en is high
    initial q = 0; always @* if (en) q = d;
endmodule

module gime86_chip (
    input ck, rst, test_pin, input [15:0] a, input rw, input [7:0] d_in, input [2:0] il,     // il: the pins, high at rest
    output [7:0] d_out, output d_oe, output e, q, irq_n, firq_n, output [2:0] s,
    input [7:0] ramd, output [8:0] z, output ras_n, cas_n, wea_n, web_n, input [1279*4-1:0] font,
    output [2:0] video, output [1:0] r, g, b, output hsync_n, vsync_n, inside, hs, vs, output [8:0] line_o
);
    wire n_rst = ~rst;
    wire [4:0] div; wire f2 = div[0], f1 = div[1], t = div[2], n1 = div[3], h0 = div[4];

    // ---- register writes: latches open while E is high
    wire [15:0] wr9; wire wr22, wr23, mmu_sel, pal_sel, rd92, rd93; wire [7:0] bus;
    gime_regsel rs (.a(a), .e(e), .rw(rw), .wr9x(wr9), .wr22(wr22), .wr23(wr23), .mmu_sel(mmu_sel), .pal_sel(pal_sel));
    gime_irqsel is (.a(a), .e(e), .rw(rw), .rd92(rd92), .rd93(rd93));
    wire wr95 = wr9[5];                                                // gime_regsel: its low four bits; the other four are the same register by use
    reg [7:0] ff90, ff98, ff99, ff9d, ff9e, ff9f, ff95; reg [5:0] ff91, ff92, ff93, ff9a; reg [3:0] ff94, ff9c;
    always @* if (rst) ff90 = 0; else if (wr9[0])  ff90 = bus;
    always @* if (rst) ff91 = 0; else if (wr9[1])  ff91 = bus[5:0];
    always @* if (rst) ff92 = 0; else if (wr9[2])  ff92 = bus[5:0];
    always @* if (rst) ff93 = 0; else if (wr9[3])  ff93 = bus[5:0];
    always @* if (rst) ff94 = 0; else if (wr9[4])  ff94 = bus[3:0];
    always @* if (rst) ff95 = 0; else if (wr95)    ff95 = bus;
    always @* if (rst) ff98 = 0; else if (wr9[8])  ff98 = bus;
    always @* if (rst) ff99 = 0; else if (wr9[9])  ff99 = bus;
    always @* if (rst) ff9a = 0; else if (wr9[10]) ff9a = bus[5:0];
    always @* if (rst) ff9c = 0; else if (wr9[12]) ff9c = bus[3:0];
    always @* if (rst) ff9d = 0; else if (wr9[13]) ff9d = bus;
    always @* if (rst) ff9e = 0; else if (wr9[14]) ff9e = bus;
    always @* if (rst) ff9f = 0; else if (wr9[15]) ff9f = bus;
    reg ddr; always @* if (rst) ddr = 0; else if (wr23) ddr = bus[2];   // gime_ff22 with the reset added
    reg [7:2] vdg; always @* if (rst) vdg = 0; else if (wr22 & ddr) vdg = bus[7:2];
    wire coco = ff90[7], mc3 = ff90[3];
    wire e1, e2; gime_ff91test tt (.test_pin(test_pin), .d1(ff91[1]), .d2(ff91[2]), .q1(e1), .q2(e2));

    // ---- SAM bits: set and cleared by the address alone. The all-RAM bit (column 15 19383 / 19688) is written out here
    wire [10:0] sam; gime_sam sb (.a(a), .e(e), .rw(rw), .reset_n(n_rst), .was(sam), .now(sam), .now_n());
    wire ty, ffd = (a[15:4] == 12'hFFD) & e & ~rw;
    gime_sambit tb (.n_even(a[3:0] != 4'd14), .n_odd(a[3:0] != 4'd15), .page_n(~ffd), .reset_n(n_rst), .was(ty), .bit_o(ty), .bit_n());

    // ---- E and Q
    wire fast; gime_eq eq (.ck(ck), .f1(f1), .t(t), .n1(n1), .h0(h0), .r1(sam[10]), .fast(fast), .q(q), .e(e));

    // ---- the two small memories
    wire pal_rd, pal_wr, mmu_rd, mmu_wr; gime_arrayrw arw (.a(a), .e(e), .rw(rw), .e2(e2), .pal_rd(pal_rd), .pal_wr(pal_wr), .mmu_rd(mmu_rd), .mmu_wr(mmu_wr));
    wire [3:0] mrow, prow; gime_mmu_addr mad (.regsel(mmu_sel), .tr(ff91[0]), .cpu(a[15:13]), .a(a[3:0]), .r(mrow));
    wire [95:0] palette, mapper;
    genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : cells
        gime86_hold p (.en(pal_wr & prow == i), .d(bus[5:0]), .q(palette[i*6 +: 6]));
        gime86_hold m (.en(mmu_wr & mrow == i), .d(bus[5:0]), .q(mapper[i*6 +: 6]));
    end endgenerate
    wire [5:0] pout = palette[{2'b0, prow} * 6 +: 6], mout = mapper[{2'b0, mrow} * 6 +: 6];

    // ---- where the address goes
    wire [18:13] m; gime_mmu mm (.mmuen(ff90[6]), .mc3(mc3), .d(mout), .cpu(a[15:8]), .a(m));
    wire ram; gime_ramsel rsl (.nff(~&a[15:8]), .fe(&a[15:9] & ~a[8]), .m(m[18:15]), .ty(ty), .mc3(mc3), .ram(ram));
    wire rom_int, rom_ext; gime_romsel ro (.a(a), .m(m[18:14]), .rw(rw), .ty(ty), .mc3(mc3), .mc1(ff90[1]), .mc0(ff90[0]), .rom_int(rom_int), .rom_ext(rom_ext));
    wire [2:0] code, level; gime_devsel ds (.a(a), .d2(ff90[2]), .rom_en(e), .rom_int(rom_int), .rom_ext(rom_ext), .s(code));
    gime_spins sp (.test_pin(test_pin), .code(code), .a(level[1]), .b(level[0]), .c(level[2]), .s(s));

    // ---- the inner data bus and the pins
    wire drive; gime_cpurd cr (.a(a), .ram(ram), .rw(rw), .e1(e1), .e2(e2), .drive(drive));
    wire open; gime_ramtake tk (.f1(f1), .f2(f2), .t(t), .n1(n1), .a0(a[0]), .open(open));
    reg [7:0] rq; always @* if (rst) rq = 0; else if (open) rq = ramd;  // gime_ramread, its three-state drivers moved into `bus`
    wire [7:0] oe, o, ie, in;
    generate for (i = 0; i < 8; i = i + 1) begin : port
        gime_cpuport p (.s(drive), .pin(d_in[i]), .bus(bus[i]), .out_en(oe[i]), .out(o[i]), .in_en(ie[i]), .in(in[i]));
    end endgenerate
    assign d_out = o, d_oe = &oe;
    wire [5:0] fi, ff;
    // `bus`: eight wires with several drivers. With none on, they keep their level
    wire six = pal_rd | mmu_rd | rd92 | rd93;
    gime86_hold #(6) low (.en(&ie | ram | six), .d(&ie ? in[5:0] : ram ? rq[5:0] : pal_rd ? pout : mmu_rd ? mout : rd92 ? fi : ff), .q(bus[5:0]));
    gime86_hold #(2) high (.en(&ie | ram), .d(&ie ? in[7:6] : rq[7:6]), .q(bus[7:6]));

    // ---- timer, blink, interrupts
    wire border, hborder, event_q, tck, blink; wire [11:0] count;
    gime_timer_clk tc (.clk8(t), .line_clk(hs), .tins(ff91[5]), .tck(tck));
    gime_timer tm (.tck(tck), .reset(rst), .wr94(wr9[4]), .n({ff94, ff95}), .q(count), .event_q(event_q));
    gime_blink bk (.event_q(event_q), .reset(rst), .blink_on(blink));
    wire c92_n, c93_n;                                                 // the clearing circuit, both chips alike; on the 1986 its clock is crystal/2
    gime87_irqclr c2 (.ck(f2), .rst_n(n_rst), .e(e), .num_n(~rd92), .s1_n(1'b0), .s2_n(1'b0), .sel(), .clr_n(c92_n));
    gime87_irqclr c3 (.ck(f2), .rst_n(n_rst), .e(e), .num_n(~rd93), .s1_n(1'b0), .s2_n(1'b0), .sel(), .clr_n(c93_n));
    gime_irq irq (.ev({event_q, hborder, border, ~il}), .en_irq(ff92), .en_firq(ff93), .ien(ff90[5]), .fen(ff90[4]),
                  .clr92(~c92_n), .clr93(~c93_n), .irq_f(fi), .firq_f(ff), .irq_n(irq_n), .firq_n(firq_n));

    // ---- the picture half
    gime86_top top (.ck(ck), .rst(rst), .test_pin(test_pin), .blink_on(blink), .mono(ff98[4]), .bpi(ff98[5]), .level(level), .coco(coco), .bp(ff98[7]), .h50(ff98[3]), .lpr(ff98[2:0]), .ff99(ff99), .ff9a(ff9a), .ff9c(ff9c),
        .ff9d(ff9d), .ff9e(ff9e), .ff9f(ff9f), .ff22(vdg[7:3]), .v(sam[2:0]), .f(sam[9:3]), .palette(palette), .ramd(ramd), .font(font),
        .cpu_ram(ram), .cpu_fast(fast), .cpu_rw(rw), .cpu_a0(a[0]), .cpu_a({m, a[12:1]}), .pal_cpu(pal_sel), .pal_a(a[3:0]),
        .z(z), .ras_n(ras_n), .cas_n(cas_n), .wea_n(wea_n), .web_n(web_n), .div_o(div), .pal_row(prow),
        .r(r), .g(g), .b(b), .dot(), .hs(hs), .vs(vs), .border(border), .hborder(hborder), .inside(inside),
        .h_o(), .line_o(line_o), .row_o(), .start_o(), .vid_o());
    assign video = level;
    gime_syncout so (.hs(hs), .vs(vs), .hsync_n(hsync_n), .vsync_n(vsync_n), .csync());
endmodule
