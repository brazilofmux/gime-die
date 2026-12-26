; Horizontal overscan on a 1987 GIME: John Kowalski's (Sock Master's) width switch, with the rows stored turned so that the picture comes out straight.
; Built by build.py. BASIC calls DETECT ($3000) and then SHOW ($3003). See verilog/overscan.py and NOTES.md for why it works.
WINDOW  equ $8000                ; 8K of the picture at a time
HIST    equ $2000                ; not used by BASIC once SHOW runs: the last 8 rows, one page each
        org $3000
        lbra detect
        lbra show
chip    fcb 0                    ; $3006: 86, 87, or 0 = not sure
delay   fcb 26                   ; $3007: fine delay, 2 cycles a step. Left / right arrow
skip    fcb 65                   ; $3008: lines from the end of the picture to its start. Up / down arrow
; ---- which chip? The timer counts N+2 on a 1986 and N+1 on a 1987. N = 113: 2048 periods are 1024 lines on a 1987 and 1033 on a 1986
detect  pshs cc,d,x,y
        orcc #$50
        sta $ffd9
        lda #$20
        sta $ff91                ; timer from crystal / 8
        clr $ff94
        lda #113
        sta $ff95
        lda #$30                 ; timer and horizontal border
        sta $ff92
        ldx #0
        ldy #2048
        lda $ff92
d1      lda $ff92
        bita #$10
        beq d2
        leax 1,x
d2      bita #$20
        beq d1
        leay -1,y
        bne d1
        clr $ff92
        lda $ff92
        clr $ff91
        clr $ff95
        sta $ffd8
        clrb
        cmpx #1020
        blo d4
        ldb #87
        cmpx #1028
        bls d4
        ldb #86
        cmpx #1038
        bls d4
        clrb
d4      stb chip
        puls cc,d,x,y,pc
; ---- the picture
show    orcc #$50
        sta $ffd9
        clr $ff40                ; disk motor off
        lda $ff01                ; no interrupts from the PIAs, they would end SYNC
        anda #$fe
        sta $ff01
        lda $ff03
        anda #$fe
        sta $ff03
        lda $ff21
        anda #$fe
        sta $ff21
        lda $ff23
        anda #$fe
        sta $ff23
        lbsr unpack
        ldx #$ffb0
        ldy #palette
s1      lda ,y+
        sta ,x+
        cmpx #$ffc0
        bne s1
        lda #$6c                 ; CoCo 3 mode, MMU, IRQ
        sta $ff90
        lda #$80
        sta $ff98
        lda #$1e                 ; 320 wide, 16 colours, 192 lines
        sta $ff99
        clr $ff9a
        clr $ff9c
        ldd #$c000               ; $60000
        std $ff9d
        lda #$80                 ; 256 bytes a row
        sta $ff9f
frame   lda #8                   ; wait for the end of the picture
        sta $ff92
        lda $ff92
        sync
        lda #$10                 ; from here on every line
        sta $ff92
        lda $ff92
        inc frames
        ldx #keys
        ldy #5
f1      sync                     ; one key a line
        lda $ff92
        lda ,x+
        sta $ff02
        lda $ff00
        anda ,x+
        bne f2
        lda frames
        anda #7
        bne f2
        ldb ,x
        jsr b,x
f2      leax 1,x
        leay -1,y
        bne f1
        ldb skip
f3      sync
        lda $ff92
        decb
        bne f3
        sync                     ; the line before the picture
        lda $ff92
        ldx #sled
        ldb delay
        abx
        jmp ,x
sled    rmb 64,$12
        lda #$1a
        ldb #$1e
        ldx #191
line    sta $ff99                ; 256 wide at count 94 to 101
        brn line
        stb $ff99                ; 320 wide again
        ldy #10
l1      leay -1,y
        bne l1
        brn line
        brn line
        brn line
        leax -1,x
        bne line                 ; 114 cycles in all
        lbra frame
keys    fcb $df,8
        fcb kless-*
        fcb $bf,8
        fcb kmore-*
        fcb $f7,8
        fcb kup-*
        fcb $ef,8
        fcb kdown-*
        fcb $fb,$40
        fcb kbreak-*
kless   lda delay                ; earlier = fewer NOPs
        cmpa #63
        bhs k1
        inc delay
k1      rts
kmore   lda delay
        beq k1
        dec delay
        rts
kup     dec skip
        rts
kdown   inc skip
        rts
kbreak  clr $ff92
        clr $ff90
        sta $ffd8
        sta $ffde
        clr $71                  ; cold start
        jmp [$fffe]
frames  fcb 0
; ---- unpack: every byte is XOR the byte 8 rows higher. $80+n = n+1 bytes without a change, n = n changed bytes follow
unpack  ldx #HIST
u0      clr ,x+
        cmpx #HIST+$800
        bne u0
        ldu #data
        clr row
        clr zeros
        clr lits
        lda #250
        sta turn
        lda #$30
        sta block
u1      lda row
        anda #31
        bne u2
        lda block
        sta $ffa4
        inc block
        lda #$80
        sta page
        ldx #WINDOW              ; clear 8K
u11     clr ,x+
        cmpx #WINDOW+$2000
        bne u11
u2      lda row
        anda #7
        adda #$20
        clrb
        tfr d,x                  ; this row's page of HIST
        lda page
        ldb turn
        tst row
        bne u3
        ldb #244                 ; line 0 opens the normal way
u3      tfr d,y                  ; its page of the picture, and where in it
        lda #181
        sta left
u4      tst zeros
        bne u6
        tst lits
        bne u5
        lda ,u+
        bmi u45
        sta lits
        bra u5
u45     anda #$7f
        inca
        sta zeros
        bra u6
u5      dec lits
        lda ,u+
        eora ,x
        sta ,x
        bra u7
u6      dec zeros
u7      lda ,x+
        sta ,y
        tfr y,d
        incb                     ; stay in the page
        tfr d,y
        dec left
        bne u4
        inc page
        lda turn
        suba #28
        sta turn
        inc row
        lda row
        cmpa #192
        lbne u1
        lda #$3c                 ; what BASIC has there
        sta $ffa4
        rts
row     fcb 0
zeros   fcb 0
lits    fcb 0
turn    fcb 0
block   fcb 0
page    fcb 0
left    fcb 0
palette fcb 0,9,18,27,36,45,54,63,7,56,14,21,28,35,42,49
data    incdata
