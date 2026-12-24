// Every line of the frame, every setting: the 1987's first and end lines equal the 1986's and the documented heights; setting 10 has neither.
module check_vcount87(input [8:0] line, input h50, input [1:0] lpf, output ok);
  wire f, e, f86, e86, last_n; wire [7:0] s, s86;
  gime87_vcount u(line, h50, lpf, f, e, s);
  gime_vcount v(line, h50, lpf, last_n, f86, e86, s86);
  wire [8:0] height = lpf == 0 ? 9'd192 : lpf == 1 ? (h50 ? 9'd201 : 9'd199) : 9'd225;
  wire [8:0] start  = h50 ? (lpf == 0 ? 9'd68 : lpf == 1 ? 9'd64 : 9'd51) : (lpf == 0 ? 9'd41 : lpf == 1 ? 9'd39 : 9'd24);
  assign ok = s == s86 && (line > (h50 ? 9'd312 : 9'd261) ||
      ({f, e} == {f86, e86} && f == (lpf != 2 && line == start) && e == (lpf != 2 && line == start + height)));
endmodule
