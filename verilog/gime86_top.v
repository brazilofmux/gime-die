// 1986 GIME, the modules joined: the picture half. Crystal and register bits in, RAM pins, R G B and sync out.
// The processor half (registers, SAM bits, mapper, palette, timer, interrupts, E and Q, data pins) is around it in gime86_chip.v.
// The logic is in the modules, each read from the die on its own. This file holds only the wires and the storage between them.
// With all cpu_ inputs at 0 the processor asks for nothing and the picture runs alone.
// check_frame86.py runs whole frames with a model of the RAM chips and compares every dot with the documented picture.
//
// No circuit here is taken from the 1987 any more. NOT READ, filled in so that it can run:
//  - `late`: the order of two events at the first picture line, see `load_a`. From wire lengths, tools/racepath86.py; the full clock between them is the model's.
module gime86_cell (input ck, set_n, clr_n, d, output reg q);          // flip-flop with set and clear
    always @(posedge ck or negedge clr_n or negedge set_n) if (!clr_n) q <= 1'b0; else if (!set_n) q <= 1'b1; else q <= d;
endmodule

module gime86_phase (input open, d, output reg q);                     // one latch of the colour phase line. No clear: its clear pin is tied to the supply. The first one opens while ck is high, read on both chips
    always @* if (open) q = d;
endmodule

module gime86_top #(parameter HB = 2, parameter LATE = 1) (
    input ck, rst, test_pin, blink_on, mono, bpi,                                // FF98 D4, D5
    input coco, bp, h50, input [2:0] lpr, input [7:0] ff99, input [5:0] ff9a, input [3:0] ff9c, input [7:0] ff9d, ff9e, ff9f,
    input [7:3] ff22, input [2:0] v, input [6:0] f,                    // the chip's copy of FF22; SAM V2-V0, F6-F0
    input [95:0] palette, input [7:0] ramd, input [1279*4-1:0] font,   // font: 128 characters x 8 rows x 5 dots, bit 4 of 5 = leftmost
    input cpu_ram, cpu_fast, cpu_rw, cpu_a0, input [18:1] cpu_a,          // the processor's RAM access: gime86_chip.v
    input pal_cpu, input [3:0] pal_a,                                  // 1 = the palette is addressed by the processor (FFB0-FFBF)
    output [8:0] z, output ras_n, cas_n, wea_n, web_n, output [4:0] div_o, output [3:0] pal_row,
    output [2:0] level, output [1:0] r, g, b, output dot, hs, vs, border, hborder, inside,
    output [6:0] h_o, output [8:0] line_o, output [3:0] row_o, output [18:3] start_o, output [18:1] vid_o
);
    reg hq;                                                            // the end-of-line flip-flop, column 3 14725
    // ---- clocks: the divider changes when the crystal falls (ring_taps.v)
    // Three resets: rst, rst_div (never on a CoCo 3 board, where TEST is high) and rst_line: gime_reset.v
    wire div_n, line_rn; gime_reset_div rdv (.rst_n(~rst), .test_pin(test_pin), .div_n(div_n)); wire rst_div = ~div_n;
    reg [4:0] dlow; always @(negedge ck) if (rst_div) dlow <= 0; else dlow <= dlow + 5'd1;
    // The last two stages, crystal/64 and /128, start again at every line end: their clear V 22344 (rows 15988 and 15288) is the output 14384 of
    // the AND2 in column 3 at 14375 (reset 14416, NOT end-of-line flip-flop 14485 = V 21851), the twin of the one that clears the line's counter.
    reg [1:0] dhigh; wire line_end = rst_div | hq; always @(negedge ck or posedge line_end) if (line_end) dhigh <= 0; else if (&dlow) dhigh <= dhigh + 2'd1;
    wire [6:0] div = {dhigh, dlow};
    wire f2 = div[0], f1 = div[1], t = div[2], n1 = div[3], h0 = div[4], h1 = div[5], h2 = div[6];
    wire t1, l1, l2, t2, t3, t4, pulse_n;
    ring_taps ring (.h({div[2:0], ck}), .t1(t1), .l1(l1), .l2(l2), .t2(t2), .t3(t3), .t4(t4), .pulse_n(pulse_n));
    wire ck_n = ~n1;                                                   // the line counter's clock
    gime_reset_line rln (.rst_n(~rst), .ck16(n1), .ck32(h0), .line_n(line_rn));

    // ---- modes
    wire ag = ff22[7]; wire [2:0] gm = ff22[6:4]; wire css = ff22[3];
    wire coco3, text, attr_en, graphics, cres1, x5; wire [2:1] hres;
    gime_mode mode (.coco(coco), .bp(bp), .ff99(ff99[4:0]), .ag(ag), .gm(gm), .v0(v[0]), .coco3(coco3), .text(text), .attr_en(attr_en),
                    .graphics(graphics), .hres(hres), .cres1(cres1), .x5(x5));
    wire [2:0] code; gime_lines lines (.coco3(coco3), .ag(ag), .v(v), .lpr(lpr), .code(code));
    wire sel14, sel7, sel3;
    gime_dotrate rate (.hres(hres), .cres({cres1, attr_en}), .gfx(graphics), .txt(text), .sel14(sel14), .sel7(sel7), .sel3(sel3));
    gime_dotclock dck (.f2(f2), .f1(f1), .t(t), .n1(n1), .sel14(sel14), .sel7(sel7), .sel3(sel3), .dot(dot));

    // ---- along the line
    reg [6:0] h; wire [6:0] h_next; wire hq_next;
    gime_hstep hstep (.h(h), .q(hq), .reset_n(line_rn), .h_next(h_next), .q_next(hq_next));
    always @(posedge ck_n) begin h <= h_next; hq <= hq_next; end
    wire eol_n, eight_n; gime_hline_gates hg (.h(h), .eol_n(eol_n), .eight_n(eight_n));
    wire sync, sync_o; gime_hsync hsl (.ck_n(ck_n), .eol_n(eol_n), .eight_n(eight_n), .reset_n(line_rn), .sync_in(sync), .other_in(sync_o), .sync(sync), .other(sync_o));
    reg hs1, hs2; always @(posedge dot) begin hs1 <= sync; hs2 <= hs1; end
    assign hs = hs2;
    wire p_start, p_end, b_start, b_end, pic, p_idle, vis, hblank;
    gime_hgates hgt (.h(h), .x5(x5), .p_idle(p_idle), .p_start(p_start), .p_end(p_end), .b_start(b_start), .b_end(b_end));
    reg ps1, ps2; always @(posedge ck_n) if (~line_rn) begin ps1 <= 0; ps2 <= 0; end else begin ps1 <= p_start; ps2 <= ps1; end
    gime_hlatch pl (.ck(ck_n), .start_dly(ps2), .stop(p_end), .clear_n(line_rn), .q_in(pic), .qn_in(p_idle), .q(pic), .qn(p_idle));
    gime_hlatch bl (.ck(ck_n), .start_dly(b_start), .stop(b_end), .clear_n(line_rn), .q_in(vis), .qn_in(hblank), .q(vis), .qn(hblank));
    reg [2:0] hb; always @(posedge dot) hb <= {hb[1:0], p_idle};
    assign hborder = HB == 0 ? p_idle : hb[HB-1];

    // ---- down the frame
    reg [8:0] line; reg end_q; wire [8:0] line_next; wire end_next;
    gime_vstep vstep (.line(line), .end_q(end_q), .h50(h50), .lpf(ff99[6:5]), .line_next(line_next), .end_next(end_next));
    // Both are clocked by NOT the picture start strobe (V 17501): two inverters in column 6, 11093 -> 11127 -> V 19250 -> 11336 (bit 0) and
    // 11233 -> 11196 -> V 19513 -> 10987 (end_q). So the line number steps when the strobe ends, after the frame latches have used it.
    always @(negedge p_start or posedge rst) if (rst) begin line <= 0; end_q <= 0; end else begin line <= line_next; end_q <= end_next; end
    wire vblank;
    gime_vlatches vl (.line(line), .h50(h50), .lpf(ff99[6:5]), .rst(rst), .g(p_start), .border_prev(border), .vsync_prev(vs), .wide_prev(vblank),
                      .border(border), .vsync(vs), .wide(vblank));

    // ---- rows
    reg step; wire [3:0] row; wire row_end, underline, load_r, clear_r;
    gime_rowdecode rd (.lpr(code), .row(row), .row_end(row_end), .count11_n(), .underline(underline));
    always @(posedge p_start or posedge hs or posedge rst) if (rst) step <= 0; else if (hs) step <= 0; else step <= row_end;             // clear 9706 = NOR2 column 17 9222 (sync V 5497, reset)
    // The border latch and the step flip-flop start from the same edge. LATE = 1: the address counter's load lets go after the step has passed.
    reg late; always @(posedge ck) late <= border;
    wire load_a = border | (LATE != 0 & late);
    gime_rowload rl (.coco(coco), .step(step), .vborder(load_a), .reset_n(~rst), .load(load_r), .clear(clear_r));
    wire [3:0] rset_n = ~({4{load_r}} & ff9c), rclr_n = ~(({4{load_r}} & ~ff9c) | {4{clear_r}});
    genvar i;
    // bit 0's clock 10086 = V 5345 = the inverter column 18 11050 on V 5497, horizontal sync: a row counts when sync ENDS
    generate for (i = 0; i < 4; i = i + 1) begin : rc
        wire tick; if (i == 0) assign tick = ~hs; else assign tick = ~row[i-1];
        gime86_cell s (.ck(tick), .set_n(rset_n[i]), .clr_n(rclr_n[i]), .d(~row[i]), .q(row[i]));
    end endgenerate
    reg half; wire half_d; gime_semihalf sh (.lpr(code), .row(row), .d_was(half), .d(half_d));
    always @(posedge ck) half <= half_d;

    // ---- screen address
    wire [18:3] src, a; gime_vstart_src vs0 (.coco3(coco3), .ff9d(ff9d), .ff9e(ff9e), .sam_f(f), .start(src));
    wire m16, m32, m64, m128; gime_vsel vsel (.hres(hres), .attr(attr_en), .gfx(graphics), .txt(text), .m16(m16), .m32(m32), .m64(m64), .m128(m128));
    wire [8:3] tg, ack; gime_vrow vrow (.a(a[8:3]), .m16(m16), .m32(m32), .m64(m64), .m128(m128), .x5(x5), .hven(ff9f[7]), .t(tg));
    gime_vrow_clocks vck (.t(tg), .hven(ff9f[7]), .row_n(~step), .ck(ack));
    generate for (i = 3; i < 19; i = i + 1) begin : ad
        wire tick; if (i < 9) assign tick = ack[i]; else assign tick = ~a[i-1];
        gime86_cell s (.ck(tick), .set_n(~(load_a & src[i])), .clr_n(~(rst | load_a & ~src[i])), .d(~a[i]), .q(a[i]));
    end endgenerate
    wire step_clk; gime_xclk xck (.vis(vis), .p(m16 | m32), .q(m16 | m64), .div(div), .step_clk(step_clk));
    wire [6:0] x, xset_n, xclr_n; gime_vaddr_load xl (.reset(rst), .load(p_start), .d(ff9f[6:0]), .clr_n(xclr_n), .set_n(xset_n));
    generate for (i = 0; i < 7; i = i + 1) begin : xc
        wire tick; if (i == 0) assign tick = step_clk; else assign tick = ~x[i-1];
        gime86_cell s (.ck(tick), .set_n(xset_n[i]), .clr_n(xclr_n[i]), .d(~x[i]), .q(x[i]));
    end endgenerate
    wire [18:1] sum; wire [18:1] vid; wire [8:1] low;
    gime_vsum add ({a[18:5], a[4] & vis, a[3] & vis}, x, sum);
    gime_vlow vlow (.vis(vis), .line(line[3:0]), .start(a), .x(x), .a(low));
    assign vid = {sum[18:9], low};

    // ---- RAM
    reg hold; wire hold_next, u, s1;
    always @(posedge ck) if (rst_div) hold <= 0; else hold <= hold_next;   // the loop's memory; its set and clear last several clocks
    gime_ramctl ram (.c16(n1), .t1(t1), .l1(l1), .t2(t2), .ram(cpu_ram), .h0(h0), .fast(cpu_fast), .rst_n(div_n), .hold(hold), .rw(cpu_rw), .sel(cpu_a0),
                     .u(u), .hold_next(hold_next), .ras_n(ras_n), .cas_n(cas_n), .wea_n(wea_n), .web_n(web_n));
    gime_colsel cs (.c16(n1), .u(u), .l2(l2), .s1(s1));
    gime_zmux zm (.s1(s1), .s2(ck_n), .cpu(cpu_a), .vid(vid), .z(z));

    // ---- the bytes: first and third register, then the second stage
    wire strobe = n1 & t1 & t2 & t3 & t4, p1 = t1 & ~l2 & ~n1;
    wire s1a, s3a, s1b, s3b;
    gime_fetch  fa (.c32(h0), .c64(~h1), .c128(h2), .hres(hres), .attr(attr_en), .gfx(graphics), .txt(text), .slot1(s1a), .slot3(s3a));
    gime_fetch2 fb (.c32(h0), .c64(~h1), .c128(h2), .hres(hres), .attr(attr_en), .gfx(graphics), .txt(text), .slot1b(s1b), .slot3b(s3b));
    wire open1 = strobe & s1a | p1 & s1b, open3 = strobe & s3a | p1 & s3b;
    reg [7:0] first, third;
    always @* if (open1) first = ramd;
    always @* if (open3) third = ramd;
    wire load; gime_load ld (.pulse_n(pulse_n), .n1(n1), .c32(h0), .c64(~h1), .hres(hres), .gfx(graphics), .txt(text), .load(load));
    reg [7:0] at, rb; always @(posedge dot) if (load) begin at <= first; rb <= third; end

    // ---- letters
    wire font6, font5, invert; gime_oldfont of (.coco3(coco3), .ag(ag), .gm(gm[1:0]), .s(third[6:5]), .r(rb[6:5]), .font6(font6), .font5(font5), .invert(invert));
    wire [4:0] glyph = font[{font6, font5, third[4:0], row[2:0]} * 5 +: 5];
    wire clr_n, fg; reg [6:0] sr; wire [6:0] sr_d;
    gime_textshift ts (.load(load), .p(glyph), .q(sr), .d(sr_d));      // empty cell, five dots, empty cell; zeros behind
    always @(posedge dot or negedge clr_n) if (!clr_n) sr <= 0; else sr <= sr_d;
    gime_textpixel tp (.row3(row[3]), .reset_n(~rst), .pixel(sr[6]), .underline(underline), .attr6(at[6]), .attr7(at[7]), .attr_en(attr_en),
                       .blink_on(blink_on), .shift_clr_n(clr_n), .fg(fg));

    // ---- graphics
    wire [7:0] gd, q; wire gsel; gime_bytesel bs (.n1(n1), .hres(hres), .gfx(graphics), .first(first), .third(third), .sel(gsel), .d(gd));
    gime_gfxshift gs (.clk(dot), .clear_n(~rst & graphics), .d(gd), .cres1(cres1), .attr_en(attr_en), .shift(~load), .fill(1'b0), .q(q));
    wire g0; wire [1:0] g1; wire g2, g3;
    gime_gfxcolor gc (.q(q[3:0]), .graphics(graphics), .coco3(coco3), .cres1(cres1), .attr_en(attr_en), .gfx0_n(g0), .gfx1_n(g1), .gfx2_n(g2), .gfx3_n(g3));

    // ---- colour number, palette, pins
    reg side; wire side_ck, side_next, left;
    gime_semiside ss (.pulse_n(pulse_n), .ring(l2), .c32(h0), .text(text), .hres2(hres[2]), .z(side), .z_clk(side_ck), .z_next(side_next), .left(left));
    always @(posedge side_ck) side <= side_next;
    wire [3:0] let, blk, color, color_d; wire [3:1] og;
    gime_oldtext ot (.coco3(coco3), .text(text), .attr_en(attr_en), .ag(ag), .css(css), .r7(rb[7]), .pix(fg ^ invert), .letter(let));
    gime_oldsemi os (.coco3(coco3), .ag(ag), .r(rb), .lower(half), .right(~left), .block(blk));
    gime_oldgfx  og0 (.coco3(coco3), .graphics(graphics), .gm0(gm[0]), .css(css), .q1(q[1]), .gfx(og));
    gime_textcolor tc (.fg(fg), .invert(invert), .coco3(coco3), .text(text), .attr_en(attr_en), .attr(at[5:0]), .k(rb[7]), .m(~ag), .n(~coco3),
                       .other0_n(g0), .other1_n(g1), .other2_n(g2), .other3_n({3'b111, g3}), .old(let | blk | {og, 1'b0}), .color(color), .color_d(color_d));
    reg [3:0] cr; always @(posedge dot) cr <= color_d;
    assign pal_row = pal_cpu ? pal_a : ~cr;
    wire blank; wire [5:0] pal = palette[{2'b0, pal_row} * 6 +: 6], bcol;
    gime_border bd (.ff9a(ff9a), .coco(coco), .ag(ag), .gm2(gm[2]), .gm1(gm[1]), .css(css),
                    .hblank(hblank), .vblank(vblank), .hborder(hborder), .vborder(border), .colour(bcol), .inside(inside), .blank(blank));
    gime_rgbout ro (.clk(dot), .rst(rst), .inside(inside), .pal(pal), .border(bcol), .r(r), .g(g), .b(b), .all_same());

    // ---- composite video. The eight latches of the phase line are open on alternate halves of the crystal, the first one while it is high
    // (it would move burst and picture together). level = {c, a, b}, weights 4 2 1; the drivers and the pad are left out.
    wire open_n, close_n, shut, win, csync; wire [7:0] line8; wire [8:0] tap = {line8, t};
    gime_burst_gates bg (.h(h), .b_idle(hblank), .open_n(open_n), .close_n(close_n));
    gime_burst bu (.ck_n(ck_n), .open_n(open_n), .close_n(close_n), .reset_n(line_rn), .shut_in(shut), .win_in(win), .shut(shut), .win(win));
    gime_syncout so (.hs(hs), .vs(vs), .hsync_n(), .vsync_n(), .csync(csync));
    generate for (i = 0; i < 8; i = i + 1) begin : ph gime86_phase p (.open(ck ^ i[0]), .d(tap[i]), .q(line8[i])); end endgenerate
    gime_composite_gates cg (.line(line8), .pal({r[1], g[1], b[1], r[0], g[0], b[0]}), .mono(mono), .bpi(bpi), .burst_win(win), .blank(blank), .csync(csync),
                             .a(level[1]), .b(level[0]), .c(level[2]));
    assign div_o = dlow, h_o = h, line_o = line, row_o = row, start_o = a, vid_o = vid;
endmodule
