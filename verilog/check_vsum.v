// The gates add, and the pins see A1-A8 then A9-A16 on Z0-Z7, A17 then A18 on Z8: every address bit once.
module check_vsum(input wire [18:3] start, input wire [7:1] x, input wire s2, input wire [18:1] cpu, output wire ok);
    wire [18:1] a; gime_vsum u(start, x, a);
    wire [18:1] want = {start, 2'b00} + {11'd0, x};
    wire [8:0] z0, z1;
    gime_zmux m0(1'b0, s2, cpu, a, z0);
    gime_zmux m1(1'b1, s2, cpu, a, z1);
    wire [18:1] seen = {z1[8], z0[8], z1[7:0], z0[7:0]};
    assign ok = (a == want) & (seen == (s2 ? cpu : want));
endmodule
