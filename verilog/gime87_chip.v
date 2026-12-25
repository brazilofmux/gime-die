// 1987 GIME, both halves joined: the same pins as gime86_chip.v, so the same benches run it (check_chip87.py, boot87.py).
// The logic is in the modules, each read from the die on its own. This file holds only the wires and the storage between them.
//
// TAKEN from the 1986, because on this chip only the function or a part of it is read: the register write strobes (gime_regsel, gime_irqsel), the mapper's
// address side and its off gates (gime_mmu_addr, gime_mmu), the FF91 test bits' gates (gime_ff91test). The notes list what is read of each.
// NOT READ on either chip: see the head of gime86_chip.v. Also marked TAKEN in gime87_top.v.
module gime87_chip (
    input ck, rst, test_pin, input [15:0] a, input rw, input [7:0] d_in, input [2:0] il,     // il: the pins, high at rest
    output [7:0] d_out, output d_oe, output e, q, irq_n, firq_n, output [2:0] s,
    input [7:0] ramd, output [8:0] z, output ras_n, cas_n, wea_n, web_n, input [1279*4-1:0] font,
    output [2:0] video, output [1:0] r, g, b, output hsync_n, vsync_n, inside, hs, vs, output [8:0] line_o
);
    wire n_rst = ~rst;
    wire [4:0] div; wire f2 = div[0], f1 = div[1], t = div[2], n1 = div[3], h0 = div[4];

    // ---- register writes: latches open while E is high
    wire [15:0] wr9; wire wr22, wr23, mmu_sel, rd92, rd93; wire [7:0] bus;
    gime_regsel rs (.a(a), .e(e), .rw(rw), .wr9x(wr9), .wr22(wr22), .wr23(wr23), .mmu_sel(mmu_sel), .pal_sel());
    gime_irqsel is (.a(a), .e(e), .rw(rw), .rd92(rd92), .rd93(rd93));
    wire wr95 = wr9[5];                                                // one strobe for all eight bits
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

    // ---- SAM bits: set and cleared by the address alone
    wire [11:0] sam; gime87_sam sb (.a(a), .e(e), .rw(rw), .reset_n(n_rst), .was(sam), .now(sam), .now_n());
    wire ty = sam[11];

    // ---- E and Q
    wire fast; gime87_eq eq (.ck(ck), .c4(f1), .c8(t), .c16(n1), .h0(h0), .r1(sam[10]), .fast(fast), .q(q), .e(e));

    // ---- the two small memories
    wire pal_rd, pal_wr, mmu_rd, mmu_wr, pal_pg, mmu_pg, pal_cpu;             // unlike the 1986, a write waits for E and Q both high, and the processor has the palette's address while either is
    gime87_arraysel asl (.a(a), .pal(pal_pg), .map(mmu_pg));
    gime87_palctl pc (.e(e), .q(q), .rw(rw), .t(pal_pg), .e2(e2), .cpu_addr(pal_cpu), .rd(pal_rd), .wr(pal_wr));
    gime87_mapctl mc (.e(e), .q(q), .rw(rw), .map(mmu_pg), .rd(mmu_rd), .wr(mmu_wr));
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
    wire ram, drive; gime87_cpurd cr (.a(a), .m(m[18:15]), .rw(rw), .ty(ty), .mc3(mc3), .rst_n(n_rst), .e1(e1), .e2(e2), .ram(ram), .drive(drive));
    wire rom_int, rom_ext; gime87_romsel ro (.a(a), .m(m[18:14]), .rw(rw), .ty(ty), .mc3(mc3), .mc1(ff90[1]), .mc0(ff90[0]), .rom_int(rom_int), .rom_ext(rom_ext));
    wire [2:0] code, level; gime87_devsel ds (.a(a), .d2(ff90[2]), .rom_en(e), .rom_int(rom_int), .rom_ext(rom_ext), .s(code));
    gime_spins sp (.test_pin(test_pin), .code(code), .a(level[1]), .b(level[0]), .c(level[2]), .s(s));

    // ---- the inner data bus and the pins
    wire open_n; gime87_ramtake tk (.c2(f2), .c4(f1), .c8(t), .c16(n1), .late(a[0]), .strobe_n(open_n));
    reg [7:0] rq; always @* if (rst) rq = 0; else if (!open_n) rq = ramd;  // gime87_ramread, its three-state drivers moved into `bus`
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
    wire border, hborder, tck, blink, event_next; wire [11:0] count_next; reg [11:0] count; reg event_q;
    gime87_timer_clk tc (.clk8(t), .hsync(hs), .tins(ff91[5]), .wr94(wr9[4]), .tck(tck));
    gime87_timer_next tm (.wr94(wr9[4]), .n({ff94, ff95}), .q(count), .q_next(count_next), .event_next(event_next));
    always @(posedge tck or posedge rst) if (rst) begin count <= 0; event_q <= 0; end else begin count <= count_next; event_q <= event_next; end
    gime_blink bk (.event_q(event_q), .reset(rst), .blink_on(blink));
    wire c92_n, c93_n;                                                 // the clearing circuit, both chips alike; here its clock is crystal/8
    gime87_irqclr c2 (.ck(t), .rst_n(n_rst), .e(e), .num_n(~rd92), .s1_n(1'b0), .s2_n(1'b0), .sel(), .clr_n(c92_n));
    gime87_irqclr c3 (.ck(t), .rst_n(n_rst), .e(e), .num_n(~rd93), .s1_n(1'b0), .s2_n(1'b0), .sel(), .clr_n(c93_n));
    gime_irq irq (.ev({event_q, hborder, border, ~il}), .en_irq(ff92), .en_firq(ff93), .ien(ff90[5]), .fen(ff90[4]),
                  .clr92(~c92_n), .clr93(~c93_n), .irq_f(fi), .firq_f(ff), .irq_n(irq_n), .firq_n(firq_n));

    // ---- the picture half
    gime87_top top (.ck(ck), .rst(rst), .blink_on(blink), .mono(ff98[4]), .bpi(ff98[5]), .level(level), .coco(coco), .bp(ff98[7]), .h50(ff98[3]), .lpr(ff98[2:0]), .ff99(ff99), .ff9a(ff9a), .ff9c(ff9c),
        .ff9d(ff9d), .ff9e(ff9e), .ff9f(ff9f), .ff22(vdg[7:3]), .v(sam[2:0]), .f(sam[9:3]), .palette(palette), .ramd(ramd), .font(font),
        .cpu_ram(ram), .cpu_fast(fast), .cpu_rw(rw), .cpu_a0(a[0]), .cpu_a({m, a[12:1]}), .pal_cpu(pal_cpu), .pal_a(a[3:0]),
        .z(z), .ras_n(ras_n), .cas_n(cas_n), .wea_n(wea_n), .web_n(web_n), .div_o(div), .pal_row(prow),
        .r(r), .g(g), .b(b), .dot(), .hs(hs), .vs(vs), .border(border), .hborder(hborder), .inside(inside),
        .h_o(), .line_o(line_o), .row_o(), .start_o(), .vid_o());
    assign video = level;
    gime_syncout so (.hs(hs), .vs(vs), .hsync_n(hsync_n), .vsync_n(vsync_n), .csync());
endmodule
