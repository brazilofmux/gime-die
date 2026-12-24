// n = crystal clocks 0 to 15. The latches must be open at clock 5 (late = 0) or clock 7 (late = 1) and at no other.
module check_ramtake87 (input [3:0] n, input late, output ok);
    wire s;
    gime87_ramtake u (.c2(n[0]), .c4(n[1]), .c8(n[2]), .c16(n[3]), .late(late), .strobe_n(s));
    assign ok = (~s) == (n == (late ? 4'd7 : 4'd5));
endmodule
