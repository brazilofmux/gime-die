// Two claims, for every colour:
// 1. after the line has filled, hue h is the colour clock delayed by h + 10 half steps (h = 1..11)
//    or h + 11 (h = 12..15), and the burst sits on hue 3 / hue 11 (FF98 D5 = 0 / 1);
// 2. the level code {c,a,b}: sync 0, blank 2, burst 3/1, greys 2 3 5 7,
//    colours 5/1, 6/2, 7/3 and, for the brightest row, 7/5.
module check_composite(input half, input [5:0] pal, input mono, bpi, bw, blank, csync, output ok);
  reg [3:0] n = 0; reg [4:0] seen = 0;
  always @(posedge half) begin n <= n + 1; if (!seen[4]) seen <= seen + 1; end
  wire a, b, c;
  gime_composite dut(half, 1'b0, n[3], pal, mono, bpi, bw, blank, csync, a, b, c);
  wire [2:0] code = {c, a, b};
  function wave(input [3:0] now, input [4:0] delay); reg [4:0] d; begin d = {1'b0, now} - delay; wave = d[3]; end endfunction
  wire [3:0] h = pal[3:0];
  wire [4:0] delay = (h <= 11) ? h + 5'd10 : h + 5'd11;
  wire w = wave(n, delay);
  wire grey = h == 0 || pal == 63 || mono;
  wire bu = wave(n, bpi ? 5'd21 : 5'd13);
  reg [2:0] want;
  always @* begin
    if (csync) want = 0;
    else if (blank) want = (bw && !mono) ? (bu ? 3 : 1) : 2;
    else if (grey) case (pal[5:4]) 0: want = 2; 1: want = 3; 2: want = 5; 3: want = 7; endcase
    else case (pal[5:4]) 0: want = w ? 5 : 1; 1: want = w ? 6 : 2; 2: want = w ? 7 : 3; 3: want = w ? 7 : 5; endcase
  end
  // The burst window lies inside blanking and outside sync.
  wire legal = !bw || (blank && !csync);
  assign ok = !seen[4] || !legal || code == want;
endmodule
