// Every state, every row length, HVEN on and off. A9 up ripple from A8, so bits 3-8 are all that is needed.
module check_vrow(input [8:3] a, input [1:0] base, input x5, hven, output ok);
  wire [8:3] t, idle, pulse;
  gime_vrow u(a, base == 0, base == 1, base == 2, base == 3, x5, hven, t);
  gime_vrow_clocks c0(t, hven, 1'b1, idle);
  gime_vrow_clocks c1(t, hven, 1'b0, pulse);
  wire [8:3] flip = ~idle & pulse;                       // stages whose clock rises when the row pulse starts
  wire [5:0] step = hven ? 6'd32 : base == 0 ? 6'd2 : base == 1 ? (x5 ? 6'd5 : 6'd4) : base == 2 ? (x5 ? 6'd10 : 6'd8) : (x5 ? 6'd20 : 6'd16);
  wire gap = !hven && base == 1 && x5 && a[7:3] == 5'b11011;   // the missing carry: 256 too little, only here
  assign ok = (a ^ flip) == a + step + {gap, 5'd0};
endmodule
