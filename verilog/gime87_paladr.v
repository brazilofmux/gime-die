// 1987 GIME: the four colour registers and the palette's address. Read from the die; see NOTES.md "FROM THE COLOUR BITS TO THE PALETTE".
// The clock pins of the four registers sit on three wires (V 10027, V 11243, V 12759); that they carry one clock is ASSUMED here.
// Not read: which level of cpu_addr picks the processor at the switches (by use, as in gime87_palctl.v).
module gime87_paladr(
    input  wire clk,
    input  wire reset_n,        // the chip's reset wire, low = clear (all four clear pins followed to it)
    input  wire [3:0] color_d,  // inverted colour bits from gime87_color.v
    input  wire [3:0] a,        // CPU A0-A3
    input  wire cpu_addr,       // gime87_palctl.v
    output wire [3:0] pal       // array rows: bit 0 = 9009 -> 8640, bit 1 = 8676, bit 2 = 8705, bit 3 = 8739
);
    // flip-flops 5 5218, 0 7940, 0 8568, 2 6718, each with the buffer (type 328) below it. The colour bit reaches the
    // palette upright, so one inversion lies between color_d and the switch; it is placed here by use.
    reg [3:0] r;
    always @(posedge clk or negedge reset_n) if (!reset_n) r <= 4'b0; else r <= ~color_d;
    // switches 4 9068, 0 9396, 0 9606, 0 9186
    assign pal = cpu_addr ? a : r;
endmodule
