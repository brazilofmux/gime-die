# Writes model86/top.cc, model87/top.cc and gaps.inc from the Verilog in ../verilog. You need this only after a change to the Verilog.
# usage (in cpp/): YOSYS=path/to/yosys python make_cpp.py          (yosys, or yowasp-yosys from pip)
# yosys joins the modules and writes C++ (write_cxxrtl), ../tools/cxxfix.py repairs two faults in that, and this file adds to the C++:
#   - under every "src" reference, the line of Verilog that it points to;
#   - "GAP n" at every place that was not read from that chip's die. The list is below; a pattern that no longer fits its file is an error.
import importlib, os, re, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(here, '..', 'verilog'); yosys = os.environ.get('YOSYS', 'yosys')
# kind: ASSUMED  = filled in so that the model can run, no reading behind it
#       TAKEN    = read on the other chip's die, not on this one
#       INFERRED = the circuit is read, but a level, a name or one connection is decided by what the chip does
# (chips, kind, file, pattern of the lines or '' for the whole file, text)
GAPS = [
 ('86', 'TAKEN', 'gime87_lines.v', '', 'lines per row in the CoCo 1/2 modes: gates read on the 1987 only. Luc Dion measured the same heights on both chips'),
 ('86', 'TAKEN', 'gime86_top.v', r'always .*sr <= load', 'text shift register, seven cells: read on the 1987 only'),
 ('86', 'ASSUMED', 'gime86_top.v', r'reg late;|LATE != 0', 'first picture line: the address counter lets go of its load one crystal clock after the row step. The order of the two is not read'),
 ('86', 'TAKEN', 'gime87_irqclr.v', '', 'clear of FF92/FF93: the gate-by-gate description is the 1987\'s copy; the 1986 has the same circuit on another clock'),
 ('87', 'ASSUMED', 'gime87_top.v', r'strobe_d', 'the frame latches open one crystal clock after the flip-flops on the same strobe. The delay is not read'),
 ('86 87', 'ASSUMED', 'gime%s_chip.v', r'always @\* if \(rst\) (ff9|ddr)|reg ddr;|reg \[7:2\] vdg;', 'reset clears this register. The latch has a clear pin; the wire on it is not followed for every register'),
 ('86 87', 'ASSUMED', 'gime86_chip.v', r'output reg \[W-1:0\] q', 'starts at 0 (palette, mapper registers, inner data wires). On a real chip they power up with anything; reset does not clear them'),
 ('86 87', 'ASSUMED', 'gime%s_chip.v', r'gime86_hold #\([62]\)', 'inner data wires that nothing drives keep their last level (this gives PEEK(&HFF80) = 126, as real machines do). When several drive them, the pins win'),
 ('86 87', 'ASSUMED', 'gime86_top.v', r'else if \(open\) q = d', 'colour phase line: which half of the crystal clock opens its first latch is not read. Moves burst and picture together, so no colour depends on it'),
 ('86', 'INFERRED', 'gime_zmux.v', r's2 \?', 'which level gives the RAM address to the processor'),
 ('86', 'INFERRED', 'gime_mmu.v', r'assign r = regsel', 'which level gives the mapper address to A0-A3, and that the top bit is FF91 bit 0'),
 ('86', 'INFERRED', 'gime_mmu.v', r"3'b111, cpu", 'mapper off: A18 = 1 like A16 and A17. Its tie to the supply is not found (A16 and A17 are)'),
 ('86', 'INFERRED', 'gime_timer.v', r'slow_n =', 'the slow timer clock is horizontal sync; the wire is not followed to the sync generator'),
 ('86', 'INFERRED', 'gime_vcount.v', r'h50 \? line >=', 'vertical blanking: its start is written by the lines it covers, not gate by gate'),
 ('86', 'INFERRED', 'gime_textpixel.v', r'assign fg =', '1 = letter colour, 0 = background'),
 ('86', 'INFERRED', 'gime_irq.v', r'assign pin_n =', 'IRQ and FIRQ are active low at the pin'),
 ('86 87', 'INFERRED', 'gime_cpuport.v', r'assign out = |assign in_en', 'which of the two pad wires pulls the data pin high'),
 ('87', 'INFERRED', 'gime87_paladr.v', r'r <= ~color_d|assign pal =', 'one inversion between the colour bits and the palette address, and the level that gives the palette to the processor'),
 ('87', 'INFERRED', 'gime87_mmu.v', r'assign (r|a)', 'which level of the select wires is which'),
 ('87', 'INFERRED', 'gime87_sam.v', r'assign n\[3\]', 'how number 3 is decoded from number 2'),
 ('87', 'INFERRED', 'gime87_step.v', r'assign step =', 'the sense of the border and vertical sync inputs'),
 ('87', 'INFERRED', 'gime87_blank.v', r's50_n =|assign blank', 'four of the seven 50 Hz inputs are followed; how the border cells use blank is by use'),
 ('87', 'INFERRED', 'gime87_xcount.v', r'assign start', 'the start wire is high for a start'),
]
WHOLE = ['gate delays inside the chip: none. Everything settles at once, twice per crystal clock (every 17.5 ns)',
         'the pads: outputs are 0 or 1. Voltages of R, G, B and of the composite pin are not modelled (composite = a level 0-7, weights 4:2:1 inferred)',
         'the 1987 has a weak pull-up on each address pin; where its gate connects is not read. The model needs all its inputs driven']
sys.path.insert(0, V); os.environ['YOSYS'] = yosys
out = {}; table = []
for year in ('86', '87'):
    files = importlib.import_module('check_chip' + year).FILES
    text = {f: open(os.path.join(V, f)).read().split('\n') for f in files}; hit = {}; seen = {}
    for n, (chips, kind, f, pat, why) in enumerate(GAPS, 1):
        if year not in chips: continue
        f = f % year if '%s' in f else f
        lines = [i for i, l in enumerate(text[f], 1) if not l.lstrip().startswith('//') and (re.search(pat, l) if pat else re.search(r'assign|wire .*=|always', l))]
        if not lines: sys.exit('gap %d: nothing in %s fits %s' % (n, f, pat))
        for i in lines: hit[f, i] = (n, kind, why)
        seen[n] = 0; table.append((int('19' + year), n, kind, f, lines[0], why))
    with tempfile.TemporaryDirectory() as d:
        for f in files: open(os.path.join(d, f), 'w').write('\n'.join(text[f]))
        r = subprocess.run([yosys, '-q', '-p', 'read_verilog %s; hierarchy -check -top gime%s_chip; proc; flatten; opt_clean; write_cxxrtl top.cc' % (' '.join(files), year)], cwd=d, capture_output=True, text=True)
        if r.returncode: sys.exit(r.stderr[-2000:])
        subprocess.run([sys.executable, os.path.join(here, '..', 'tools', 'cxxfix.py'), 'top.cc'], cwd=d, check=True, capture_output=True)
        cc = open(os.path.join(d, 'top.cc')).read().split('\n')
    new = []
    for l in cc:
        m = re.match(r'(\t*)// (\\src: |cells? )(.*)', l)
        if not m: new.append(l); continue
        refs = []                                          # (component, file, line), each once
        if m[2] == '\\src: ': refs = [('', f, int(i)) for f, i in re.findall(r'([\w.]+\.v):(\d+)\.', m[3])]
        else:
            for c in m[3].split(' '):
                k = re.match(r'(?:\$flatten)?(.*?)\$([\w.]+\.v):(\d+)\$', c)
                if k: refs.append((k[1].replace('\\', '').strip('.'), k[2], int(k[3])))
        refs = [r for r in dict.fromkeys(refs) if r[1] in text]
        for c, f, i in refs:
            t = ' '.join(text[f][i - 1].split()).rstrip('\\')
            if m[2] == '\\src: ' and t.startswith('module'): t = ''
            new.append('%s// %s%s:%d%s' % (m[1], '[' + c + '] ' if c else '', f, i, '   ' + t[:230] if t else ''))
        for n, k, why in dict.fromkeys(hit[f, i] for c, f, i in refs if (f, i) in hit): seen[n] += 1; new.append('%s// GAP %d %s: %s' % (m[1], n, k, why))
    missing = [n for n in seen if not seen[n]]
    if missing: sys.exit('gaps without a place in the C++ of 19%s: %s' % (year, missing))
    head = ['// GENERATED by make_cpp.py from ../verilog/gime%s_chip.v and its modules. Do not edit: change the Verilog.' % year,
            '// The logic of the 19%s GIME as read from its die. The comments show the lines of Verilog each statement comes from: [component] file:line text.\n// Numbers such as "column 6 11093" or "V 18177" in them are places on the die.' % year,
            '// "GAP n" marks every place that was not read from this die:'] + ['//   GAP %d %s (%s:%d): %s' % g[1:] for g in table if g[0] == int('19' + year)] + ['// Not modelled at all:'] + ['//   ' + w for w in WHOLE]
    os.makedirs(os.path.join(here, 'model' + year), exist_ok=True); open(os.path.join(here, 'model' + year, 'top.cc'), 'w').write('\n'.join(head + new))
    print('19' + year, len(new), 'lines,', len(seen), 'gaps at', sum(seen.values()), 'places')
q = lambda s: '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
open(os.path.join(here, 'gaps.inc'), 'w').write('// GENERATED by make_cpp.py: chip, number, kind, Verilog file, line, text\n' + ''.join('{%d, %d, %s, %s, %d, %s},\n' % (y, n, q(k), q(f), l, q(w)) for y, n, k, f, l, w in table)
    + ''.join('{0, 0, "NOT MODELLED", "", 0, %s},\n' % q(w) for w in WHOLE))
