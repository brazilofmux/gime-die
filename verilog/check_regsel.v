module check_regsel (input [15:0] a, input ph, q, wr_n, reset_n, input [10:0] was, output ok);
    wire [15:0] w; wire w22, w23, m, pal;
    gime_regsel u (.a(a), .ph(ph), .q(q), .wr_n(wr_n), .wr9x(w), .wr22(w22), .wr23(w23), .mmu_sel(m), .pal_sel(pal));
    // documented addresses, only for the registers whose path is read
    localparam [15:0] READ = 16'hF73F;
    wire en = ph & ~wr_n;
    wire [15:0] want = (en && a[15:4] == 12'hFF9) ? ((16'd1 << a[3:0]) & READ) : 16'd0;
    wire mirror = a[15:5] == 11'b1111_1111_001;        // FF20-FF3F
    wire [10:0] now, now_n;
    gime_sam s (.a(a), .ph(ph), .reset_n(reset_n), .was(was), .now(now), .now_n(now_n));
    // documented SAM addresses: V0-V2 = FFC0-FFC5, F0-F6 = FFC6-FFD3, R1 = FFD8/FFD9; even clears, odd sets
    wire inpage = ph && a >= 16'hFFC0 && a <= 16'hFFDF;
    reg [10:0] exp; integer i;
    always @* begin
        exp = was;
        for (i = 0; i < 11; i = i + 1)
            if (inpage && a[4:1] == (i == 10 ? 12 : i)) exp[i] = a[0];
    end
    wire samok = !reset_n || (now == exp && now_n == ~exp);
    // reset clears every bit unless its set address is being written at that moment
    wire rstok = reset_n || inpage || now == 11'd0;
    assign ok = samok && rstok && w == want
             && w22 == (en & q & mirror & (a[3:0] == 4'h2))
             && w23 == (en & q & mirror & (a[3:0] == 4'h3))
             && pal == (a >= 16'hFFB0 && a <= 16'hFFBF)
             && m == (q && a >= 16'hFFA0 && a <= 16'hFFBF);
endmodule
