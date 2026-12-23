// The 1987 gates against the 1986 gates: once the phase lines have filled, the same level code for every input.
module check_composite87 (input half, t, input [5:0] pal, input mono, bpi, burst_win, blank, csync, output ok);
    reg [3:0] seen = 0;
    always @(posedge half) if (!seen[3]) seen <= seen + 1;
    wire a6, b6, c6, a7, b7, c7;
    wire [7:0] line;
    gime_phases ph (half, 1'b0, t, line);
    gime_composite old (half, 1'b0, t, pal, mono, bpi, burst_win, blank, csync, a6, b6, c6);
    gime87_composite new87 (line, pal, mono, bpi, burst_win, blank, csync, a7, b7, c7);
    assign ok = !seen[3] || {a6, b6, c6} == {a7, b7, c7};
endmodule
