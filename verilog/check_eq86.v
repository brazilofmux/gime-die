// 1986 against 1987: E, Q and the held speed bit, for any speed bit at any time.
module check_eq86 (input clk, input r1, output ok);
    reg [4:0] n = 0; always @(posedge clk) n <= n + 1;
    wire f, q, e, f7, q7, e7;
    gime_eq   a (.ck(clk), .f1(n[1]), .t(n[2]), .n1(n[3]), .h0(n[4]), .r1(r1), .fast(f), .q(q), .e(e));
    gime87_eq b (.ck(clk), .c4(n[1]), .c8(n[2]), .c16(n[3]), .h0(n[4]), .r1(r1), .fast(f7), .q(q7), .e(e7));
    assign ok = {f, q, e} == {f7, q7, e7};
endmodule
