// The 1987's end of frame and field sync lines: equal to the 1986's on every line of the frame.
module check_vstep87(input [8:0] line, input end_q, h50, output ok);
  wire [8:0] n6, n7; wire e6, e7, s0, s1;
  gime_vstep   u6(.line(line), .end_q(end_q), .h50(h50), .lpf(2'b00), .line_next(n6), .end_next(e6));
  gime87_vstep u7(.line(line), .end_q(end_q), .h50(h50), .line_next(n7), .end_next(e7), .sync_start(s0), .sync_stop(s1));
  wire [8:0] last = h50 ? 9'd312 : 9'd261;
  wire same = n6 == n7 && e6 == e7 && s1 == (~line[8] & line[1]);      // for every line number, reachable or not
  wire lines = line > last || (e7 == (line == last) && s0 == (line == last));
  assign ok = same && lines;
endmodule
