// 1986 GIME (TCC1014 / VC2645QC): text-row decoders, transcribed gate by gate from the die photos.
// Rows and columns are metal-photo positions; see NOTES.md. Only gates that were read are here.
// Not here because it is not read: the counter's reset, and how code 110 (11 lines) ends its row.
// The underline rows (none, none, none, 7, 8, 8, 9, 9 for lpr 0-7) were confirmed on a real CoCo 3 with a 1986 GIME.
module gime_rowdecode (
    input  wire [2:0] lpr,        // lines-per-row code on the wires V 6266, V 6809 (upper), V 7249
    input  wire [3:0] row,        // row counter
    output wire       row_end,    // column 15 NAND8, output 8625, WITHOUT its unread input (row 8344)
    output wire       count11_n,  // column 15 NAND4, low at count 11 in code 110; destination not traced
    output wire       underline   // column 17 NAND3, output 8517
);
    wire [2:0] l = lpr, ln = ~lpr;
    wire [3:0] b = row, bn = ~row;

    // end of row: one NAND per code
    wire e000 = ~(ln[2] & ln[1] & ln[0]);
    wire e001 = ~(ln[2] & ln[1] &  l[0] & b[0]);
    wire e010 = ~(ln[2] &  l[1] & ln[0] & b[1]);
    wire e011 = ~(ln[2] &  l[1] &  l[0] & b[3]);
    wire e100 = ~( l[2] & ln[1] & ln[0] & b[3] & b[0]);
    wire e101 = ~( l[2] & ln[1] &  l[0] & b[3] & b[1]);
    assign row_end = ~(e000 & e001 & e010 & e011 & e100 & e101);

    // code 110 has its own path
    wire code110 = ~(ln[2] | ln[1] | l[0]);                      // column 16 NOR3, output 9147
    assign count11_n = ~(b[0] & b[1] & b[3] & code110);

    // underline row
    wire u10x = ~( l[2] & ln[1] & b[3] & bn[2] & bn[1] & bn[0]); // column 17, output 7013
    wire u11x = ~( l[2] &  l[1] & b[3] & bn[2] & bn[1] &  b[0]); // column 17, output 7469
    wire u011 = ~(ln[2] &  l[1] & l[0] & bn[3] & b[2] & b[1] & b[0]); // column 16, output 8726
    assign underline = ~(u10x & u11x & u011);
endmodule
