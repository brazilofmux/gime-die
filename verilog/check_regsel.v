module check_regsel (input [15:0] a, input e, rw, reset_n, input [10:0] was, output ok);
    wire [15:0] w; wire w22, w23, m, pal;
    gime_regsel u (.a(a), .e(e), .rw(rw), .wr9x(w), .wr22(w22), .wr23(w23), .mmu_sel(m), .pal_sel(pal));
    // documented addresses, only for the registers whose path is read
    localparam [15:0] READ = 16'hF73F;
    wire en = e & ~rw;                                 // a write counts only while E is high
    wire [15:0] want = (en && a[15:4] == 12'hFF9) ? ((16'd1 << a[3:0]) & READ) : 16'd0;
    wire r92, r93;
    gime_irqsel i1 (.a(a), .e(e), .rw(rw), .rd92(r92), .rd93(r93));
    wire [10:0] now, now_n;
    gime_sam s (.a(a), .e(e), .rw(rw), .reset_n(reset_n), .was(was), .now(now), .now_n(now_n));
    // documented SAM addresses: V0-V2 = FFC0-FFC5, F0-F6 = FFC6-FFD3, R1 = FFD8/FFD9; even clears, odd sets
    wire inpage = en && a >= 16'hFFC0 && a <= 16'hFFDF;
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
             && w22 == (en && a == 16'hFF22)
             && w23 == (en && a == 16'hFF23)
             && pal == (a >= 16'hFFB0 && a <= 16'hFFBF)
             && m == (a >= 16'hFFA0 && a <= 16'hFFAF)
             && r92 == (e && rw && a == 16'hFF92) && r93 == (e && rw && a == 16'hFF93);
endmodule
