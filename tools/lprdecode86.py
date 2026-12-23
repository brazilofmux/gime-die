# The 1986 GIME's end-of-row decoder as read from the die (NOTES.md, "Lines-per-row decoder read"), evaluated for every
# lines-per-row code and row count. L2 L1 L0 = the three code wires, b0..b3 = row counter bits. Each term is a NAND
# whose output goes to one 8-input NAND in column 15 (inputs 8379-8625, output 8344), so any true term ends the row.
TERMS = {                                                        # column, rows of the inputs
    '000': lambda L2, L1, L0, b0, b1, b2, b3: not L2 and not L1 and not L0,             # c15 8064 8101 8135
    '001': lambda L2, L1, L0, b0, b1, b2, b3: not L2 and not L1 and L0 and b0,          # c16 8447 8413 8377 8342
    '010': lambda L2, L1, L0, b0, b1, b2, b3: not L2 and L1 and not L0 and b1,          # c16 8098 8132 8168 8202+8237
    '011': lambda L2, L1, L0, b0, b1, b2, b3: not L2 and L1 and L0 and b3,              # c16 8064 8030 7992 7958
    '100': lambda L2, L1, L0, b0, b1, b2, b3: L2 and not L1 and not L0 and b3 and b0,   # c15 7854 7889 7925 7958 7996
    '101': lambda L2, L1, L0, b0, b1, b2, b3: L2 and not L1 and L0 and b3 and b1,       # c16 8692 8656 8622 8586 8552
    '110': lambda L2, L1, L0, b0, b1, b2, b3: L2 and L1 and not L0 and b3 and b1 and b0,       # c15 8695 8729 8767 8799, output 8659 = 8625
}   # row 8344 was first taken for an eighth input; it is the output, to the flip-flop column 16 9515-9920
# The underline row: three NANDs into a NAND3 (column 17 rows 8412 8447 8482, output 8517), so any true term marks it.
UNDER = {
    '10x': lambda L2, L1, L0, b0, b1, b2, b3: L2 and not L1 and b3 and not b2 and not b1 and not b0,      # c17 7050-7225
    '11x': lambda L2, L1, L0, b0, b1, b2, b3: L2 and L1 and b3 and not b2 and not b1 and b0,              # c17 7259-7434
    '011': lambda L2, L1, L0, b0, b1, b2, b3: not L2 and L1 and L0 and not b3 and b2 and b1 and b0,       # c16 8764-9006
}
DOC = {0: 1, 1: 1, 2: 2, 3: 8, 4: 9, 5: 10, 6: 11, 7: None}     # documented lines per row
def fires(terms, code):
    L = [code >> 2 & 1, code >> 1 & 1, code & 1]
    return [n for n in range(16) if any(f(*L, *[n >> k & 1 for k in range(4)]) for f in terms.values())]
if __name__ == '__main__':
    print('LPR  row end fires at counts    first  documented  underline row')
    for c in range(8):
        hit, u = fires(TERMS, c), fires(UNDER, c)
        print(f'{c:03b}  {" ".join(map(str, hit)) or "-":26} {hit[0] if hit else "-":>5}  {DOC[c] or "no limit":>10}  {" ".join(map(str, u)) or "-"}')
