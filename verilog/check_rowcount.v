// Rows follow each other as documented (CoCo 3) and as measured by Luc Dion (CoCo 1/2, gime-measurements 1.2, section 9).
// left = lines still to come in this row; it must reach 0 exactly when the chip steps.
module check_rowcount (input coco, input [2:0] code, input [3:0] ff9c, row, output ok);
    wire [3:0] next; wire step;
    gime_rowstep u (.coco(coco), .vborder(1'b0), .code(code), .ff9c(ff9c), .row(row), .row_next(next), .step(step));
    wire [3:0] first; gime_rowstep v (.coco(coco), .vborder(1'b1), .code(code), .ff9c(ff9c), .row(row), .row_next(first), .step());
    // CoCo 3: rows run 0 .. n-1 from any line inside a row; code 7 never ends
    wire [3:0] n = code == 7 ? 4'd15 : code == 6 ? 4'd11 : code == 5 ? 4'd10 : code == 4 ? 4'd9 : code == 3 ? 4'd8 : code == 2 ? 4'd2 : 4'd1;
    wire inside = row < n;
    wire ok3 = code == 7 ? (!step && next == row + 4'd1) : !inside || (step == (row == n - 4'd1) && next == (step ? 4'd0 : row + 4'd1));
    // CoCo 1/2: count the lines of a row that starts at FF9C, by hand from the published table
    wire [3:0] p = row + 4'd1;
    wire end1 = code == 0 | (code == 1 & p[0]) | (code == 2 & p[1]) | (code == 6 & (p == 11 | p == 15));
    wire old = code == 0 | code == 1 | code == 2 | code == 6;        // the only codes the old modes make
    wire ok1 = !old || (step == end1 && next == (end1 ? ff9c : p));
    // Above and below the picture: always FF9C in the old modes. In CoCo 3 mode the clear wins when a step falls there.
    wire okb = first == (!coco & step ? 4'd0 : ff9c);
    assign ok = (coco ? ok1 : ok3) & okb;
endmodule
