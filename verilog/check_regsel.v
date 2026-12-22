module check_regsel (input [15:0] a, input ph, q, rst, output ok);
    wire [15:0] w; wire w22, w23, m;
    gime_regsel u (.a(a), .ph(ph), .q(q), .rst(rst), .wr9x(w), .wr22(w22), .wr23(w23), .mmu_sel(m));
    // documented addresses, only for the registers whose path is read
    localparam [15:0] READ = 16'hC533;
    wire en = ph & ~rst;
    wire [15:0] want = (en && a[15:4] == 12'hFF9) ? ((16'd1 << a[3:0]) & READ) : 16'd0;
    wire mirror = a[15:5] == 11'b1111_1111_001;        // FF20-FF3F
    assign ok = w == want
             && w22 == (en & q & mirror & (a[3:0] == 4'h2))
             && w23 == (en & q & mirror & (a[3:0] == 4'h3))
             && m == (q && a >= 16'hFFA0 && a <= 16'hFFBF);
endmodule
