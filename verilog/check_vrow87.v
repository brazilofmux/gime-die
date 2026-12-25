// Every state, every row length, HVEN on and off, for the 1987 row step.
module check_vrow87(input [8:3] a, input [1:0] base, input x5, hven, output ok);
  wire [8:3] t;
  gime87_vrow u(a, base == 0, base == 1, base == 2, base == 3, x5, hven, t);
  wire [8:3] flip; gime87_vrow_hven h(t, hven, flip);
  wire [5:0] step = hven ? 6'd32 : base == 0 ? 6'd2 : base == 1 ? (x5 ? 6'd5 : 6'd4) : base == 2 ? (x5 ? 6'd10 : 6'd8) : (x5 ? 6'd20 : 6'd16);
  wire extra = !hven && base == 1 && !x5 && a[7:3] == 5'b11011;   // 32-byte rows: a carry too many, only here. 40-byte rows: right everywhere
  assign ok = (a ^ flip) == a + step + {extra, 5'd0};
endmodule
