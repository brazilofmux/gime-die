// 1987 GIME, the modules joined: the picture half. Same ports as gime86_top.v, so the same benches run it.
// The processor half is around it in gime87_chip.v. This file holds only the wires and the storage between the modules.
// check_frame87.py runs whole frames with a model of the RAM chips and compares every dot with the documented picture.
//
// Built differently from the 1986, as read from this die (NOTES: "THE 1987 MODULES ARE JOINED"):
//  - the line position is one chain with the crystal divider: h[2:0] are its last three stages, and the line ends at 113;
//  - field, border and row step follow signal E, the visible part of the line (`vis`), not the picture start;
//  - the screen address and the FF9F offset are synchronous counters. The start address is taken by the row step during vertical sync.
//
// The mode gates (gime_mode) are the 1986 module, but every output is read here and equal, HRES1's two old-mode terms too.
// No circuit here is TAKEN from the 1986 unread any more. Files named gime_*.v used here are the same gates on both chips.
// Some wires are still named or given their sense BY USE; the head of each file says which. The pad circuits are not read.
// INFERRED: `strobe_d`, the frame latches open a moment after the row step on the same strobe has taken its data. Luc Dion's last FF9D write that counts, 452
//   cycles after field sync, decides it: the model gives 453 this way and 339 the other way. The delay itself is not read.
module gime87_cell16 (input ck, clr_n, sel, ci, dat, output co, output reg q);   // one 795 px counter cell with its flip-flop
    wire d; gime87_count c (.ci(ci), .sel(sel), .dat(dat), .q(q), .co(co), .d(d));
    always @(posedge ck or negedge clr_n) if (!clr_n) q <= 1'b0; else q <= d;
endmodule

module gime87_top (
    input ck, rst, test_pin, blink_on, mono, bpi,                                // FF98 D4, D5
    input coco, bp, h50, input [2:0] lpr, input [7:0] ff99, input [5:0] ff9a, input [3:0] ff9c, input [7:0] ff9d, ff9e, ff9f,
    input [7:3] ff22, input [2:0] v, input [6:0] f,                    // the chip's copy of FF22; SAM V2-V0, F6-F0
    input [95:0] palette, input [7:0] ramd, input [1279*4-1:0] font,   // font: 128 characters x 8 rows x 5 dots, bit 4 of 5 = leftmost
    input cpu_ram, cpu_fast, cpu_rw, cpu_a0, input [18:1] cpu_a,          // the processor's RAM access: gime87_chip.v
    input pal_cpu, input [3:0] pal_a,                                  // 1 = the palette is addressed by the processor
    output [8:0] z, output ras_n, cas_n, wea_n, web_n, output [4:0] div_o, output [3:0] pal_row,
    output [2:0] level, output [1:0] r, g, b, output dot, hs, vs, border, hborder, inside,
    output [6:0] h_o, output [8:0] line_o, output [3:0] row_o, output [18:3] start_o, output [18:1] vid_o
);
    genvar i;
    // ---- clocks: the divider changes when the crystal falls (ring_taps.v). Its last three stages are the first bits of the line position
    reg hq;                                                            // the end-of-line flip-flop, 9 4696
    wire div_n; gime_reset_div rdv (.rst_n(~rst), .test_pin(test_pin), .div_n(div_n));     // OR2 9 11258 -> V 16538 -> V 17509 -> V 18363 -> V 19185 -> V 20397: TEST is high on the board, so RESET never stops the clocks
    reg [4:0] dlow; always @(negedge ck) if (~div_n) dlow <= 0; else dlow <= dlow + 5'd1;
    wire line_end = rst | hq;                                          // AND2 10 5396: h3-h6. h1 and h2 have their own, AND2 11 5218 (`hend`), with the divider's reset, which TEST high holds off
    wire hend = ~div_n | hq; reg [1:0] dhigh; always @(negedge ck or posedge hend) if (hend) dhigh <= 0; else if (&dlow) dhigh <= dhigh + 2'd1;
    wire [6:0] div = {dhigh, dlow};
    wire f2 = div[0], f1 = div[1], t = div[2], n1 = div[3], h0 = div[4], h1 = div[5], h2 = div[6];
    wire t1, l1, l2, t2, t3, t4, pulse_n;
    ring_taps ring (.h({div[2:0], ck}), .t1(t1), .l1(l1), .l2(l2), .t2(t2), .t3(t3), .t4(t4), .pulse_n(pulse_n));
    wire ck_n = ~n1;                                                   // rises when a count begins
    wire sb_n = ~(n1 & ~t);                                            // the per-count strobe V 15712: low in the third quarter of a count
    wire sb = ~sb_n;                                                   // inverter 10 5114

    // ---- modes
    wire ag = ff22[7]; wire [2:0] gm = ff22[6:4]; wire css = ff22[3];
    wire coco3, text, attr_en, graphics, cres1, x5; wire [2:1] hres;
    gime_mode mode (.coco(coco), .bp(bp), .ff99(ff99[4:0]), .ag(ag), .gm(gm), .v0(v[0]), .coco3(coco3), .text(text), .attr_en(attr_en),
                    .graphics(graphics), .hres(hres), .cres1(cres1), .x5(x5));
    wire [2:0] code; gime87_lines lines (.coco(coco), .ag(ag), .v(v), .gm(gm), .lpr(lpr), .code(code), .old1_n(), .old2_n());
    wire sel14, sel7, sel3;
    gime_dotrate rate (.hres(hres), .cres({cres1, attr_en}), .gfx(graphics), .txt(text), .sel14(sel14), .sel7(sel7), .sel3(sel3));
    gime_dotclock dck (.f2(f2), .f1(f1), .t(t), .n1(n1), .sel14(sel14), .sel7(sel7), .sel3(sel3), .dot(dot));

    // ---- along the line: four ripple stages above the divider, 10 6718, 8 6004, 7 5166, 10 6212
    wire [6:0] h; assign h[2:0] = {h2, h1, h0};
    generate for (i = 3; i < 7; i = i + 1) begin : lc
        wire tick = ~h[i-1]; gime86_cell s (.ck(tick), .set_n(1'b1), .clr_n(~line_end), .d(~h[i]), .q(h[i]));
    end endgenerate
    wire eol_n = ~&{h[6], h[5], h[4], h[0]}, eight_n = ~&{~h[6], ~h[5], ~h[4], h[3]};    // 113: 9 5532. 8: 8 5568
    always @(posedge sb or posedge rst) if (rst) hq <= 0; else hq <= ~eol_n;
    wire sync, sync_o; gime_hsync hsl (.ck_n(sb_n), .eol_n(eol_n), .eight_n(eight_n), .reset_n(~rst), .sync_in(sync), .other_in(sync_o), .sync(sync), .other(sync_o));   // 9 5706 + 8 5322
    reg hs1, hs2; always @(posedge dot) begin hs1 <= sync; hs2 <= hs1; end               // 10 4678, 10 5656
    assign hs = hs2;
    wire pic, p_idle, on, hblank, p_start;
    gime87_xstart xs (.h(h), .wide(x5), .idle(p_idle), .start(p_start));
    wire p_end = x5 ? &{h[6], h[5], ~h[4], ~h[3], h[2], ~h[1], h[0]} : &{h[6], ~h[5], h[4], h[3], h[2], ~h[1], h[0]};   // 101: 9 6158. 93: 9 5846
    reg ps1, ps2, ps3; always @(posedge sb) if (rst) begin ps1 <= 0; ps2 <= 0; end else begin ps1 <= p_start; ps2 <= ps1; end    // 8 4818, 8 3664
    always @(posedge sb_n) ps3 <= ps2;                                                   // 7 3386, on the strobe itself
    gime_hlatch pl (.ck(sb_n), .start_dly(ps3), .stop(p_end), .clear_n(~rst), .q_in(pic), .qn_in(p_idle), .q(pic), .qn(p_idle));          // 8 4172 + 4310
    gime87_hblank hbl (.h(h), .sb_n(sb_n), .reset_n(~rst), .on_in(on), .off_in(hblank), .on(on), .off(hblank));
    reg vis; always @(posedge ck_n) vis <= on;                                           // signal E, 7 5934: 17 to 110
    reg [1:0] hb; always @(posedge dot) hb <= {hb[0], p_idle};                           // 7 4594, 7 4070
    assign hborder = hb[1];

    // ---- down the frame. The three latches are open while vis is high; the line number steps when it falls (inverter 16 14520)
    reg [8:0] line; reg end_q; wire [8:0] line_next; wire end_next;
    wire vs_start, vs_stop; gime87_vstep vstep (.line(line), .end_q(end_q), .h50(h50), .line_next(line_next), .end_next(end_next), .sync_start(vs_start), .sync_stop(vs_stop));
    always @(negedge vis or posedge rst) if (rst) begin line <= 0; end_q <= 0; end else begin line <= line_next; end_q <= end_next; end
    reg strobe_d; always @(posedge ck) strobe_d <= vis;
    wire gl = vis & strobe_d, first, end_, vblank, vq;
    gime87_vcount vc (.line(line), .h50(h50), .lpf(ff99[6:5]), .first(first), .end_(end_), .sel_n());
    gime_vlatch bl (.prev(border), .rst(rst), .g(gl), .start(end_), .stop(first), .out(border));                                          // 25 15850
    gime_vlatch vl (.prev(vs), .rst(rst), .g(gl), .start(vs_start), .stop(vs_stop), .out(vs));                                             // 22 17522
    gime87_vblank vb (.line(line), .fifty(h50), .g(gl), .rst(rst), .q_in(vq), .vb_in(vblank), .q(vq), .vb(vblank));

    // ---- rows
    // 36 15578 on the phase wire crystal/16: the border one count late. Its output is the one the clear drives HIGH, so reset sets it.
    reg border_d; always @(posedge ck_n or posedge rst) if (rst) border_d <= 1; else border_d <= border;
    reg step; wire step_d; wire [3:0] row; wire row_end, underline, load_r, clear_r;
    gime_rowdecode rd (.lpr(code), .row(row), .row_end(row_end), .count11_n(), .underline());
    gime87_underline ul (.lpr(code), .row(row), .underline(underline));
    gime87_step st (.border(border_d), .vsync(vs), .row_end(row_end), .step(step_d));
    always @(posedge vis or posedge hs or posedge rst) if (rst) step <= 0; else if (hs) step <= 0; else step <= step_d;                    // 34 16078
    gime_rowload rl (.coco(coco), .step(step), .vborder(border_d), .reset_n(~rst), .load(load_r), .clear(clear_r));
    wire [3:0] rset_n = ~({4{load_r}} & ff9c), rclr_n = ~(({4{load_r}} & ~ff9c) | {4{clear_r}});
    generate for (i = 0; i < 4; i = i + 1) begin : rc                  // 33 14086, 32 13422, 28 14470, 26 14610
        wire tick; if (i == 0) assign tick = ~hs; else assign tick = ~row[i-1];
        gime86_cell s (.ck(tick), .set_n(rset_n[i]), .clr_n(rclr_n[i]), .d(~row[i]), .q(row[i]));
    end endgenerate
    reg half; wire half_d; gime_semihalf sh (.lpr(code), .row(row), .d_was(half), .d(half_d));
    always @(posedge ck) half <= half_d;

    // ---- screen address: sixteen counter cells on one clock, the row step. Load = border_d
    wire [18:3] src, a; gime_vstart_src vs0 (.coco3(coco3), .ff9d(ff9d), .ff9e(ff9e), .sam_f(f), .start(src));
    wire m16, m32, m64, m128; gime87_vsel vsel (.hres(hres), .attr(attr_en), .gfx(graphics), .txt(text), .m16(m16), .m32(m32), .m64(m64), .m128(m128));
    wire [8:3] tg, tc; gime87_vrow vrow (.a(a[8:3]), .m16(m16), .m32(m32), .m64(m64), .m128(m128), .x5(x5), .hven(ff9f[7]), .t(tg));
    gime87_vrow_hven vh (.t(tg), .hven(ff9f[7]), .c(tc));
    wire [19:8] co;
    generate for (i = 3; i < 19; i = i + 1) begin : ad
        wire ci, cx; if (i < 9) assign ci = tc[i]; else assign ci = co[i-1]; if (i > 7) assign co[i] = cx;
        gime87_cell16 s (.ck(step), .clr_n(~rst), .sel(border_d), .ci(ci), .dat(src[i]), .co(cx), .q(a[i]));
    end endgenerate
    wire step_clk; gime87_xclk xck (.vis(vis), .p(m16 | m32), .q(m16 | m64), .n1(n1), .h(h[2:0]), .step(step_clk));
    wire [6:0] x; wire [7:0] xcy; assign xcy[0] = 1'b1;
    generate for (i = 0; i < 7; i = i + 1) begin : xc
        gime87_cell16 s (.ck(step_clk), .clr_n(~rst), .sel(ps1), .ci(xcy[i]), .dat(ff9f[i]), .co(xcy[i+1]), .q(x[i]));
    end endgenerate
    wire [18:1] sum; wire [18:1] vid; wire [8:1] low;
    gime_vsum add ({a[18:5], a[4] & vis, a[3] & vis}, x, sum);
    gime_vlow vlow (.vis(vis), .line(line[3:0]), .start(a), .x(x), .a(low));
    assign vid = {sum[18:9], low};

    // ---- RAM
    reg hold; wire hold_next, u, s1;
    always @(posedge ck) if (~div_n) hold <= 0; else hold <= hold_next; // the loop's memory; its set and clear last several clocks
    gime87_ramctl ram (.c16(n1), .t1(t1), .l1(l1), .t2(t2), .ram(cpu_ram), .h0(h0), .fast(cpu_fast), .rst_n(div_n), .hold(hold),
                       .u(u), .hold_next(hold_next), .ras_n(ras_n), .cas_n(cas_n));
    gime87_we we (.rw(cpu_rw), .c16(n1), .s(ras_n), .t(cas_n), .u(u), .sel(cpu_a0), .we0_n(web_n), .we1_n(wea_n));
    gime_colsel cs (.c16(n1), .u(u), .l2(l2), .s1(s1));                                  // same gate as the 1986: NAND2 13 10874
    gime_zmux zm (.s1(s1), .s2(ck_n), .cpu(cpu_a), .vid(vid), .z(z));                      // s2: driver 13 10985, NOT crystal/16

    // ---- the bytes: latch groups X and W, then the second stage
    wire strobe = n1 & t1 & t2 & t3 & t4, p1 = t1 & ~l2 & ~n1;
    wire x_n, w_n, gsel;
    gime87_fetch fe (.n1(n1), .h0(h0), .h1(h1), .h2(h2), .hres(hres), .attr(attr_en), .gfx(graphics), .txt(text), .strobe(strobe), .p(p1), .x_n(x_n), .w_n(w_n), .sel(gsel));
    reg [7:0] bx, bw;
    always @* if (!x_n) bx = ramd;
    always @* if (!w_n) bw = ramd;
    wire load; gime87_load ld (.pulse_n(pulse_n), .n1(n1), .h0(h0), .h1(h1), .hres(hres), .gfx(graphics), .txt(text), .load(load));
    reg [7:0] at, rb; always @(posedge dot) if (load) begin at <= bx; rb <= bw; end

    // ---- letters
    wire font6, font5, invert; gime87_oldfont of (.coco3(coco3), .ag(ag), .gm(gm[1:0]), .s(bw[6:5]), .r(rb[6:5]), .font6(font6), .font5(font5), .invert(invert));
    wire [4:0] glyph = font[{font6, font5, bw[4:0], row[2:0]} * 5 +: 5];
    wire clr_n, fg; gime87_dotclear dc (.row3(row[3]), .reset_n(~rst), .clr_n(clr_n)); reg [6:0] sr;     // Empty cell, five dots, empty cell; zeros behind
    always @(posedge dot or negedge clr_n) if (!clr_n) sr <= 0; else sr <= load ? {1'b0, glyph, 1'b0} : {sr[5:0], 1'b0};
    gime87_textdot td (.pixel(sr[6]), .attr6(at[6]), .attr7(at[7]), .attr_en(attr_en), .underline(underline), .blink_on(blink_on), .fg(fg));

    // ---- graphics
    reg [7:0] q; wire [7:0] qn;
    gime87_gfxnext gn (.q(q), .d(gsel ? bx : bw), .cres1(cres1), .cres0(attr_en), .shift(~load), .next(qn));
    always @(posedge dot or posedge rst) if (rst) q <= 0; else q <= qn;
    wire g0, g1, g2, g3;
    gime87_gfxcolor gc (.q(q[3:0]), .graphics(graphics), .coco3(coco3), .cres1(cres1), .cres0(attr_en), .gfx0_n(g0), .gfx1_n(g1), .gfx2_n(g2), .gfx3_n(g3));

    // ---- colour number, palette, pins
    reg side; wire side_ck, side_next;
    gime_semiside ss (.pulse_n(pulse_n), .ring(l2), .c32(h0), .text(text), .hres2(hres[2]), .z(side), .z_clk(side_ck), .z_next(side_next), .left());
    always @(posedge side_ck) side <= side_next;
    wire [3:0] color_d;
    gime87_color co4 (.pix(fg ^ invert), .coco3(coco3), .text(text), .graphics(graphics), .attr_en(attr_en), .ag(ag), .gm0(gm[0]), .css(css), .hres2(hres[2]), .z(side),
                      .lower(half), .attr(at[5:0]), .r(rb), .q1(q[1]), .gfx0_n(g0), .gfx1_n(g1), .gfx2_n(g2), .gfx3_n(g3), .color_d(color_d));
    gime87_paladr pa (.clk(dot), .reset_n(~rst), .color_d(color_d), .a(pal_a), .cpu_addr(pal_cpu), .pal(pal_row));
    wire blank; wire [5:0] pal, rgb;
    gime87_palreg pr (.clk(dot), .reset_n(~rst), .d(palette[{2'b0, pal_row} * 6 +: 6]), .q(pal));
    gime87_blank bk (.hblank(hblank), .vblank(vblank), .blank(blank));
    wire outside = hborder | border;                                   // OR2 8 11396
    gime87_border bd (.border(outside), .coco(coco), .blank(blank), .palette(pal), .ff9a(ff9a), .ag(ag), .gm2(gm[2]), .gm1(gm[1]), .css(css), .rgb(rgb));
    assign inside = ~outside, r = {rgb[5], rgb[2]}, g = {rgb[4], rgb[1]}, b = {rgb[3], rgb[0]};

    // ---- composite video. As on the 1986 the first phase latch is open while the crystal is high (read). level = {c, a, b}
    wire open_n, close_n, shut, win, csync; wire [7:0] line8; wire [8:0] tap = {line8, t};
    gime87_burst_gates bg (.h(h), .b_idle(hblank), .open_n(open_n), .close_n(close_n));
    gime_burst bu (.ck_n(sb_n), .open_n(open_n), .close_n(close_n), .reset_n(~rst), .shut_in(shut), .win_in(win), .shut(shut), .win(win));   // 8 7138 + 6928
    gime_syncout so (.hs(hs), .vs(vs), .hsync_n(), .vsync_n(), .csync(csync));                              // XOR 12 11474
    generate for (i = 0; i < 8; i = i + 1) begin : ph gime86_phase p (.open(ck ^ i[0]), .d(tap[i]), .q(line8[i])); end endgenerate   // whether these have a clear here is not looked at; the line fills itself again in four clocks
    gime87_composite cg (.line(line8), .pal(rgb), .mono(mono), .bpi(bpi), .burst_win(win), .blank(blank), .csync(csync), .a(level[1]), .b(level[0]), .c(level[2]));
    assign div_o = dlow, h_o = h, line_o = line, row_o = row, start_o = a, vid_o = vid;
endmodule
