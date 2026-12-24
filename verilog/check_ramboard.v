// The bytes the GIME takes are the right ones, with the board's two chips in between. Half-clock steps, n = 0 to 63 (32 crystal clocks).
// D = how many HALF clocks later (17 ns each) the RAMD pins follow the chip's inner CAS than the latches do (pads, board, chips).
// A latch keeps what it sees in the last half clock it is open, so that is where the byte is compared.
// Address pins: row (s1 = 0) for a half clock before RAS falls and a full clock after, column (s1 = 1) for a full clock before CAS falls and until it rises.
module check_ramboard (input clk, input ram, fast, rw, a0, output ok);
    parameter D = 1;
    reg [5:0] n = 0; reg hold = 0, r = 0, f = 0, w = 0, a = 0, go = 0, full = 0; reg [3:0] casd = 15, whod = 0;
    wire hn, u, ras, cas, wa, wb;
    always @(posedge clk) begin
        go <= 1;
        if (!go) begin r <= ram; f <= fast; w <= ~rw; a <= a0; n <= 0; end
        else begin n <= n + 1; hold <= hn; casd <= {casd[2:0], cas}; whod <= {whod[2:0], n[4]}; if (n == 63) full <= 1; end
    end
    wire t1, l1, l2, t2; ring_taps ring (.h(n[3:0]), .t1(t1), .l1(l1), .l2(l2), .t2(t2));
    gime_ramctl x (.c16(n[4]), .t1(t1), .l1(l1), .t2(t2), .ram(r), .h0(n[5]), .fast(f), .rst_n(1'b1), .hold(hold), .rw(~w), .sel(a),
                   .u(u), .hold_next(hn), .ras_n(ras), .cas_n(cas), .wea_n(wa), .web_n(wb));
    wire s1; gime_colsel cs (.c16(n[4]), .u(u), .l2(l2), .s1(s1));
    reg [2:0] rp = 7; reg [2:0] sp = 0; reg cp = 1;     // RAS, s1 and CAS in the last half clocks
    always @(posedge clk) begin rp <= {rp[1:0], ras}; sp <= {sp[1:0], s1}; cp <= cas; end
    wire row = (~(rp[0] & ~ras) | (~s1 & ~sp[0])) & (~(rp[1] & ~rp[0]) | ~s1);
    wire col = (~(cp & ~cas) | (s1 & sp[0] & sp[1])) & (cas | s1);
    wire [4:0] cd = {casd, cas}, wd = {whod, n[4]};
    wire [1:0] ramd;                                    // {bank, 1 = picture's access}
    board_ram b (.clk(clk), .cas_n(cd[D]), .tag(wd[D]), .ramd(ramd));
    wire open; gime_ramtake t (.f2(n[1]), .f1(n[2]), .t(n[3]), .n1(n[4]), .a0(a), .open(open));
    wire mine = r & (f | ~n[5]);                        // the processor has this slot
    wire cpu = ~(open & n[0] & mine) | (ramd == {a, 1'b0});
    wire pic = (~(n[4:0] == 27) | (ramd == 2'b01)) & (~(n[4:0] == 3 & full) | (ramd == 2'b11));   // first and second byte: clocks 13 and 17
    assign ok = ~go | (cpu & pic & row & col);
endmodule
