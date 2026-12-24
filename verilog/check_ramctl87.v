// 32 crystal clocks, n = 0 to 31. The processor's wishes are fixed for the run (they are inputs held in registers).
module check_ramctl87 (input clk, input ram, fast, rw, a0, output ok);
    reg [4:0] n = 0; reg hold = 0; reg r = 0, f = 0, w = 0, a = 0; reg go = 0;
    always @(posedge clk) begin
        go <= 1;
        if (!go) begin r <= ram; f <= fast; w <= ~rw; a <= a0; n <= 0; end else begin n <= n + 1; hold <= hn; end
    end
    wire [2:0] k = n[2:0];
    wire t1 = k >= 1 && k <= 4, t2 = k >= 2 && k <= 5;     // NOT crystal/8 is high for k = 0 to 3
    wire u, hn, ras, cas, we0, we1;
    gime87_ramctl x (.c16(n[3]), .t1(t1), .l1(t1), .t2(t2), .ram(r), .h0(n[4]), .fast(f), .rst_n(1'b1), .hold(hold), .u(u), .hold_next(hn), .ras_n(ras), .cas_n(cas));
    gime87_we y (.rw(~w), .c16(n[3]), .s(ras), .t(cas), .u(u), .sel(a), .we0_n(we0), .we1_n(we1));
    wire cpu = r & (f | ~n[4]);
    wire slot = n[3] | cpu;
    wire inras = k >= 1 && k <= 4, incas = k >= 2 && k <= 4;
    assign ok = !go | ((~ras == (slot & inras)) & (~cas == (slot & incas))
              & (~we0 == (~n[3] & cpu & w & ~a & inras)) & (~we1 == (~n[3] & cpu & w & a & inras)));
endmodule
