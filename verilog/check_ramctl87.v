// 32 crystal clocks in half-clock steps, n = 0 to 63. The processor's wishes are fixed for the run (they are inputs held in registers).
// RAS low 1.0 to 6.0, CAS low 3.0 to 6.5 of each 8 clocks.
module check_ramctl87 (input clk, input ram, fast, rw, a0, output ok);
    reg [5:0] n = 0; reg hold = 0; reg r = 0, f = 0, w = 0, a = 0; reg go = 0;
    always @(posedge clk) begin
        go <= 1;
        if (!go) begin r <= ram; f <= fast; w <= ~rw; a <= a0; n <= 0; end else begin n <= n + 1; hold <= hn; end
    end
    wire [3:0] h = n[3:0];
    wire t1, l1, t2; ring_taps ring (.h(h), .t1(t1), .l1(l1), .t2(t2));
    wire u, hn, ras, cas, we0, we1;
    gime87_ramctl x (.c16(n[4]), .t1(t1), .l1(l1), .t2(t2), .ram(r), .h0(n[5]), .fast(f), .rst_n(1'b1), .hold(hold), .u(u), .hold_next(hn), .ras_n(ras), .cas_n(cas));
    gime87_we y (.rw(~w), .c16(n[4]), .s(ras), .t(cas), .u(u), .sel(a), .we0_n(we0), .we1_n(we1));
    wire cpu = r & (f | ~n[5]);
    wire slot = n[4] | cpu;
    wire inras = h >= 2 && h <= 11, incas = h >= 6 && h <= 12, inwe = h >= 2 && h <= 12;
    assign ok = !go | ((~ras == (slot & inras)) & (~cas == (slot & incas))
              & (~we0 == (~n[4] & cpu & w & ~a & inwe)) & (~we1 == (~n[4] & cpu & w & a & inwe)));
endmodule
