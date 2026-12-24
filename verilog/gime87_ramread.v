// 1987 GIME: RAM data on its way to the processor. Eight latches, each with a driver onto one CPU data wire.
// Read from the die; see NOTES.md "THE EIGHT LATCHES BETWEEN RAM AND PROCESSOR".
// Cells (type 149 + driver): D0 9 4276, D1 7 10664, D2 7 11222, D3 7 6474, D4 9 3194, D5 9 3752, D6 7 7034, D7 8 10980.
// Driver: same end as in the text dot cells, enable high = bus carries the bit. That the latch keeps the bit upright is taken from use.
// The latches open for one crystal clock in 16: gime87_ramtake.v. Not read: how the data port keeps the CPU's data apart from these drivers on a write to RAM.
module gime87_ramread(
    input  wire [7:0] ramd,     // only bit 2 is followed to its pad (V 14666)
    input  wire open,           // NOT strobe_n of gime87_ramtake.v
    input  wire reset_n,        // the chip's reset wire
    input  wire ram,            // gime87_cpurd.v: the address is RAM. Inverter 8 11616 of ram_n. No read/write term in it.
    output wire [7:0] cpud      // the chip's inner CPU data bus
);
    reg [7:0] q;
    always @* if (!reset_n) q = 8'b0; else if (open) q = ramd;
    assign cpud = ram ? q : 8'bz;
endmodule
