// The CoCo 3 board between the RAM chips and the GIME's RAMD pins, from Ty Sopko's redrawn schematic. Not part of the GIME.
// U12 74LS244: enables = /CAS, inputs = bank 0 (written by /WE0, through U10). U13 74LS374: clock = /CAS, output enable = NOT /CAS, inputs = bank 1 (/WE1, U11).
// So: /CAS low = bank 0 straight from the RAM; /CAS high = bank 1 as it was when /CAS rose.
// Data are reduced to a tag: which access they belong to. ramd = {bank, tag}.
module board_ram #(parameter T = 1) (input clk, input cas_n, input [T-1:0] tag, output [T:0] ramd);
    reg [T-1:0] u13 = 0;
    always @(posedge clk) if (!cas_n) u13 <= tag;       // follows while low, so it holds the last value from the rise on
    assign ramd = cas_n ? {1'b1, u13} : {1'b0, tag};
endmodule
