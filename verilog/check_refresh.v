// 1. Visible: the plain sum. 2. Blanking: 16 lines x 16 counts give 256 different row addresses, with or without the A4 gate.
module check_refresh(input wire [3:0] l1, l2, input wire [18:3] s, input wire [7:1] x1, x2, output wire ok);
    wire [8:1] v, p, q, r, t; wire [18:1] sum = {s, 2'b00} + x1;
    gime_vlow                 dv(1'b1, l1, s, x1, v), dp(1'b0, l1, s, x1, p), dq(1'b0, l2, s, x2, q);
    gime_vlow #(.GATE_A4(0))  dr(1'b0, l1, s, x1, r), dt(1'b0, l2, s, x2, t);
    wire differ = {l1, x1[4:1]} != {l2, x2[4:1]};
    assign ok = v == sum[8:1] && p == {l1[0], l1[3:1], x1[4:1]} && (!differ || (p != q && r != t));
endmodule
