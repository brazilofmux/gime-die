// 1987 GIME: the four colour registers and the palette's address. Read from the die; see NOTES.md "FROM THE COLOUR BITS TO THE PALETTE".
// All four registers are on one wire, the dot clock V 14852 (driver 11 4798).
// cpu_addr 1 = processor: its pin is the one beside the select in all four switches (type 162), which passes at select 1.
module gime87_paladr(
    input  wire clk,            // dot clock
    input  wire reset_n,        // the chip's reset wire, low = clear (all four clear pins followed to it)
    input  wire [3:0] color_d,  // inverted colour bits from gime87_color.v
    input  wire [3:0] a,        // CPU A0-A3
    input  wire cpu_addr,       // gime87_palctl.v
    output wire [3:0] pal       // array rows: bit 0 = 9009 -> 8640, bit 1 = 8676, bit 2 = 8705, bit 3 = 8739
);
    // flip-flops 5 5218, 0 7940, 0 8568, 2 6718, each with the buffer (type 328) below it. The wire to the switch
    // leaves the inverse output (data pin + 489) in all four, so the inverted color_d reaches the palette upright.
    reg [3:0] r;
    always @(posedge clk or negedge reset_n) if (!reset_n) r <= 4'b0; else r <= ~color_d;
    // switches 4 9068, 0 9396, 0 9606, 0 9186
    assign pal = cpu_addr ? a : r;
endmodule
