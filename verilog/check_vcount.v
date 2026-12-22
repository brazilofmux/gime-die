// For every line in the frame and every setting: one first line, one end line, the documented picture heights, and nothing at all for lpf = 10.
module check_vcount(input [8:0] line, input h50, input [1:0] lpf, output ok);
  wire last_n, first, final_; wire [7:0] sel_n;
  gime_vcount u(line, h50, lpf, last_n, first, final_, sel_n);
  wire [8:0] last = h50 ? 9'd312 : 9'd261;
  wire [8:0] height = lpf == 0 ? 9'd192 : lpf == 1 ? (h50 ? 9'd201 : 9'd199) : 9'd225;
  wire [8:0] start  = h50 ? (lpf == 0 ? 9'd68 : lpf == 1 ? 9'd64 : 9'd51) : (lpf == 0 ? 9'd41 : lpf == 1 ? 9'd39 : 9'd24);
  wire in_frame = line <= last;
  wire want_first = lpf != 2 && line == start;
  wire want_final = lpf != 2 && line == start + height;
  assign ok = !in_frame || (last_n == (line != last) && first == want_first && final_ == want_final);
endmodule

// One step of the three latches, from the state the line before should have left. Together with reset (all high, line 0) this covers every frame.
module check_vlatches(input [8:0] line, input h50, input [1:0] lpf, input border_prev, output ok);
  wire [8:0] last = h50 ? 9'd312 : 9'd261;
  wire [8:0] height = lpf == 0 ? 9'd192 : lpf == 1 ? (h50 ? 9'd201 : 9'd199) : 9'd225;
  wire [8:0] start  = h50 ? (lpf == 0 ? 9'd68 : lpf == 1 ? 9'd64 : 9'd51) : (lpf == 0 ? 9'd41 : lpf == 1 ? 9'd39 : 9'd24);
  wire [8:0] before = line == 0 ? last : line - 9'd1;
  wire b0 = !(before >= start && before < start + height), b1 = !(line >= start && line < start + height);
  wire v0 = before == last || before < 2, v1 = line == last || line < 2;
  wire w0 = before >= last - 1 || before < 5, w1 = line >= last - 1 || line < 5;
  wire border, vsync, wide, hb, hv, hw, rb, rv, rw;
  gime_vlatches u(line, h50, lpf, 1'b0, 1'b1, border_prev, v0, w0, border, vsync, wide);
  gime_vlatches shut(line, h50, lpf, 1'b0, 1'b0, border_prev, v0, w0, hb, hv, hw);
  gime_vlatches r(line, h50, lpf, 1'b1, 1'b0, border_prev, v0, w0, rb, rv, rw);
  assign ok = line > last || (vsync == v1 && wide == w1 && {hb, hv, hw} == {border_prev, v0, w0} && {rb, rv, rw} == 3'b111 &&
      (lpf == 2 ? border == border_prev                       // setting 10: whatever it was, it stays
                : border_prev != b0 || border == b1));        // the others: border outside the documented lines
endmodule

// pos counts lines from the start of the last line: last, 0, 0, 1, 2 ... It must agree with the counter all the way
// round and come back to 0 after exactly 263 or 314 lines.
module check_vframe(input [8:0] pos, input h50, input [1:0] lpf, output ok);
  wire [8:0] last = h50 ? 9'd312 : 9'd261, len = h50 ? 9'd314 : 9'd263;
  function [8:0] ln(input [8:0] p, input [8:0] l); ln = p == 0 ? l : p == 1 ? 9'd0 : p - 9'd2; endfunction
  wire [8:0] nl, np = pos + 9'd1 == len ? 9'd0 : pos + 9'd1; wire ne;
  gime_vstep s(ln(pos, last), pos == 1, h50, lpf, nl, ne);
  assign ok = pos >= len || (nl == ln(np, last) && ne == (np == 1));
endmodule
