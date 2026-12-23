// Any address, any old value: only the documented bit changes, only in a write with E high, to 1 at its odd address and to 0 at its even one.
module check_sam87 (input [15:0] a, input e, rw, reset_n, input [11:0] was, output ok);
    wire [11:0] now, now_n;
    gime87_sam s (.a(a), .e(e), .rw(rw), .reset_n(reset_n), .was(was), .now(now), .now_n(now_n));
    wire ph = e & ~rw;
    reg [11:0] exp;  integer k;
    always @* begin
        exp = was;
        if (ph) begin
            for (k = 0; k < 10; k = k + 1) if (a[15:1] == 15'h7FE0 + k) exp[k] = a[0];   // V0-V2, F0-F6: FFC0-FFD3
            if (a[15:1] == 15'h7FEC) exp[10] = a[0];                                     // R1: FFD8/FFD9
            if (a[15:1] == 15'h7FEF) exp[11] = a[0];                                     // TY: FFDE/FFDF
        end
    end
    wire quiet = !(ph && a[15:5] == 11'h7FE);
    assign ok = (!reset_n || (now == exp && now_n == ~exp)) && (reset_n || !quiet || now == 12'd0);
endmodule
