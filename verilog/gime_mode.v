// 1986 GIME (TCC1014 / VC2645QC): the mode wires that steer the text path, transcribed from the die photos. See NOTES.md.
// Inputs are register bits in true sense. The register names are inferred: the data bits and the use match the documents,
// but no address decoder has been read. Positions are metal-photo column and row.
module gime_mode (
    input  wire coco,        // latch 112: D7 of an 8-bit register, taken as FF90 bit 7 (1 = CoCo 1/2 mode)
    input  wire bp,          // latch 91: FF98 bit 7 (1 = graphics)
    input  wire cres0,       // latch 67: D0 of a D0-D4 register, taken as FF99 bit 0 (1 = attributes, in text)
    input  wire ag,          // latch 99: D7 of a D2-D7 register, taken as the chip's copy of FF22 (1 = graphics)
    // Two gates that turn attr_en on in some CoCo 1/2 graphics modes. Both need coco = 1 and ag = 1; the rest of
    // their inputs are not named, so they come in here ready made. Both are 1 whenever coco = 0.
    input  wire legacy1_n,   // column 15 NAND4, output 9290
    input  wire legacy2_n,   // column 15, 6-input NAND, output 9568 (read from one copy only)
    output wire coco3,       // V 13144 / V 13156, "G" in the notes
    output wire text,        // V 22366, "J" in the notes
    output wire attr_en      // column 13 buffer, output 10762, "C" in the notes
);
    assign coco3 = ~coco;                    // the latch's own inverse output

    // column 14 rows 4889-5029, column 15 row 5306
    wire g3   = ~(coco3 & bp);
    wire g12  = ~(coco & ag);
    wire graphics = ~(g3 & g12);
    assign text = ~graphics;                 // column 2 inverter, output 18810

    // column 11 NAND2, output 12579; column 14 NAND3, output 10025
    wire cres_n = ~(coco3 & cres0);
    assign attr_en = ~(legacy1_n & legacy2_n & cres_n);
endmodule
