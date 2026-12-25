// The 1987 register selects against the 1986's and against the documented addresses, for every address, E and R/W.
module check_regsel87 (input [15:0] a, input e, rw, output ok);
    wire [15:0] w6, w7; wire a22, a23, a92, a93, b22, b23, b92, b93, ms, ps;
    gime_regsel r6 (.a(a), .e(e), .rw(rw), .wr9x(w6), .wr22(a22), .wr23(a23), .mmu_sel(ms), .pal_sel(ps));
    gime_irqsel i6 (.a(a), .e(e), .rw(rw), .rd92(a92), .rd93(a93));
    gime87_regsel r7 (.a(a), .e(e), .rw(rw), .wr9x(w7), .wr22(b22), .wr23(b23), .rd92(b92), .rd93(b93));
    wire w = e & ~rw;
    wire [15:0] want = (w && a[15:4] == 12'hFF9 && a[3:0] != 6 && a[3:0] != 7 && a[3:0] != 11) ? 16'd1 << a[3:0] : 16'd0;
    assign ok = w6 == w7 & {a22, a23, a92, a93} == {b22, b23, b92, b93} & w7 == want
              & b22 == (w & a == 16'hFF22) & b23 == (w & a == 16'hFF23) & b92 == (e & rw & a == 16'hFF92) & b93 == (e & rw & a == 16'hFF93);
endmodule
