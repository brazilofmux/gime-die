// For every line in the frame and every setting: one first line, one end line, the documented picture heights, and nothing at all for lpf = 10.
module check_vcount(input [8:0] line, input h50, input [1:0] lpf, output ok);
  wire last_n, first, final_; wire [7:0] sel_n;
  gime_vcount u(line, h50, lpf, last_n, first, final_, sel_n);
  wire [8:0] last = h50 ? 9'd312 : 9'd261;
  wire [8:0] height = lpf == 0 ? 9'd192 : lpf == 1 ? (h50 ? 9'd201 : 9'd199) : 9'd225;
  wire [8:0] start  = h50 ? (lpf == 0 ? 9'd68 : lpf == 1 ? 9'd64 : 9'd51) : (lpf == 0 ? 9'd41 : lpf == 1 ? 9'd39 : 9'd24);
  wire in_frame = line <= last;
  wire want_first = line == last || (lpf != 2 && line == start);
  wire want_final = lpf != 2 && line == start + height;
  assign ok = !in_frame || (last_n == (line != last) && first == want_first && final_ == want_final);
endmodule
