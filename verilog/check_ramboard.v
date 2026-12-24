// The bytes the GIME takes are the right ones, with the board's two chips in between. 32 crystal clocks, n = 0 to 31.
// D = how many whole clocks later the RAMD pins follow the chip's inner CAS than the latches do (pads, board, chips).
// D = 1: everything right, both speeds, both banks. D = 0: only the processor's even byte (clock 5) is wrong. See check_ramboard.py.
module check_ramboard (input clk, input ram, fast, rw, a0, output ok, output okodd);
    parameter D = 1;
    reg [4:0] n = 0; reg hold = 0, r = 0, f = 0, w = 0, a = 0, go = 0, full = 0; reg casd = 1, whod = 0;
    wire hn, u, ras, cas, wa, wb;
    always @(posedge clk) begin
        go <= 1;
        if (!go) begin r <= ram; f <= fast; w <= ~rw; a <= a0; n <= 0; end
        else begin n <= n + 1; hold <= hn; casd <= cas; whod <= n[3]; if (n == 31) full <= 1; end
    end
    wire [2:0] k = n[2:0];
    wire t1 = k >= 1 && k <= 4, t2 = k >= 2 && k <= 5;
    gime_ramctl x (.c16(n[3]), .t1(t1), .l1(t1), .t2(t2), .ram(r), .h0(n[4]), .fast(f), .rst_n(1'b1), .hold(hold), .rw(~w), .sel(a),
                   .u(u), .hold_next(hn), .ras_n(ras), .cas_n(cas), .wea_n(wa), .web_n(wb));
    wire [1:0] ramd;                                    // {bank, 1 = picture's access}
    board_ram b (.clk(clk), .cas_n(D ? casd : cas), .tag(D ? whod : n[3]), .ramd(ramd));
    wire open; gime_ramtake t (.f2(n[0]), .f1(n[1]), .t(n[2]), .n1(n[3]), .a0(a), .open(open));
    wire mine = r & (f | ~n[4]);                        // the processor has this slot
    wire cpu = ~(open & mine) | (ramd == {a, 1'b0});
    wire pic = (~(n[3:0] == 12) | (ramd == 2'b01)) & (~(n[3:0] == 1 & full) | (ramd == 2'b11));   // first and second byte: clocks 12 and 17
    assign ok = ~go | (cpu & pic);
    assign okodd = ~go | ((cpu | ~a) & pic);
endmodule
