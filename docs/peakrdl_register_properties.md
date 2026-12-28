# SystemRDL register and field properties in PeakRDL

Paths in this file are relative to the `dev/tools/peakrdl` folder where all PeakRDL repos are checked out.

This file lists the SystemRDL properties that you can put on a register or its fields
to give them a behaviour. Examples are write-1-to-clear, clear-on-read, a counter that
counts input pulses, and a pulse on read. For each property it shows:

- the RDL code that turns it on
- the abbreviations that register documents commonly use for it
- whether each installed PeakRDL tool supports it, and how

Where the facts come from: the source code of the installed revisions, read on
2026-12-26:

| Repo | Revision |
|---|---|
| systemrdl-compiler | v1.33.0 |
| PeakRDL-regblock | v1.3.1 |
| PeakRDL-uvm | v2.4.0 |
| PeakRDL-cheader | v1.1.0 |
| PeakRDL-html | v2.12.2 |
| PeakRDL-Markdown | v1.0.3 |
| PeakRDL-docx | `f92b5a0` |
| PeakRDL-python | 4.0.0 |
| peakrdl-pdflight | 0.2.0 |

The abbreviation column is different: it shows common industry practice, not something
taken from the code. Only the UVM strings are fixed, by the UVM standard.

## Quick lookup: what you want → RDL code

| You want | RDL code on the field |
|---|---|
| Write 1 to clear | `woclr;` (same as `onwrite = woclr;`) |
| Write 1 to set | `woset;` (same as `onwrite = woset;`) |
| Write 1 to toggle | `onwrite = wot;` |
| Clear on read | `rclr;` (same as `onread = rclr;`) |
| Set on read | `rset;` (same as `onread = rset;`) |
| Any write clears the field | `onwrite = wclr;` |
| Self-clearing one-cycle pulse on write | `singlepulse;` (1-bit field, reset 0) |
| Pulse to hardware on a read | `rd_swacc;` (regblock UDP), or `swacc;` (read or write) |
| Pulse to hardware on a write | `wr_swacc;` (regblock UDP), or `swmod;` (any change by software) |
| Count input pulses | `counter; incr = <signal or field>;` (without `incr` regblock adds an `incr` input) |
| Saturating counter | `counter; incrsaturate;` |
| Flag when a count is reached | `counter; incrthreshold = <value>;` |
| Interrupt bit that holds until cleared | `intr; woclr;` (`stickybit` is the default for `intr`) |
| Interrupt on a rising edge | `posedge intr; woclr;` |
| Status the hardware writes, software only reads | `sw = r; hw = w;` |
| Control that software writes, hardware only reads | `sw = rw; hw = r;` |
| Hardware writes only when enabled | `we;` or `wel;` |
| Hardware set or clear input | `hwset;` / `hwclr;` |

## Legend for the main table

**Tool columns:**
- **rb:** PeakRDL-regblock. It generates the RTL, so it is the only tool that builds
  the behaviour into hardware.
- **uvm:** PeakRDL-uvm. **ch:** PeakRDL-cheader. **html:** PeakRDL-html.
  **md:** PeakRDL-Markdown. **docx:** PeakRDL-docx. **py:** PeakRDL-python.
  **pdf:** peakrdl-pdflight.

**Marks:**

| Mark | Meaning |
|---|---|
| ✔ | Implemented or used. The text after it says how. |
| D | Shown in the generated documentation. |
| V | Only affects the "volatile" flag: `uvm_reg_field` volatile in uvm, `is_volatile` in py. |
| X | html shows it only if you list it in html's `extra_doc_properties` option and it is set explicitly. |
| – | Not used. The tool ignores it without a warning. |
| ✘ | The tool raises an error. |
| ? | Looks unsupported from reading the code, but was not tested. |
| n/c | Not checked for this tool. |

**Other columns:**
- **hwif:** regblock's hardware interface struct: `hwif_in.<path>.<x>` (inputs) and
  `hwif_out.<path>.<x>` (outputs).
- **Used in:** the PeakRDL repos that read the property.
  - systemrdl-compiler defines and checks every built-in property, so it is not
    repeated in each row.
  - UDP marks a user-defined property from PeakRDL-regblock
    (`PeakRDL-regblock/hdl-src/regblock_udps.rdl`). Compile that file with the design
    to use them.

## Main table

### Software access (`sw`) and hardware access (`hw`)

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sw = rw (default) | `sw = rw;` | field, mem | Software reads and writes. | RW, R/W | ✔ storage + readback | ✔ `RW` | ✔ read/write split for overlapping fields only | D `rw` | D | D | ✔ ReadWrite class | D `rw` | rb, uvm, ch, html, md, docx, py, pdf |
| sw = r | `sw = r;` | field, mem | Software read only. | RO, R | ✔ readback only | ✔ `RO` | ✔ (as above) | D `r` | D | D | ✔ ReadOnly class | D `r` | rb, uvm, ch, html, md, docx, py, pdf |
| sw = w | `sw = w;` | field, mem | Software write only. Reads return 0. | WO, W | ✔ | ✔ `WO` | ✔ (as above) | D `w` | D | D | ✔ WriteOnly class | D `w` | rb, uvm, ch, html, md, docx, py, pdf |
| sw = rw1 | `sw = rw1;` | field | Read, and write only once after reset. | W1, RW1, "write once" | ? acts as `rw`; write-once is not implemented and there is no error | ✔ `W1` | – | D `rw1` | D | D | ✔ ReadWrite class | D | rb, uvm, html, md, docx, py, pdf |
| sw = w1 | `sw = w1;` | field | Write only once after reset, not readable. | WO1 | ? acts as `w` | ✔ `WO1` | – | D `w1` | D | D | ✔ WriteOnly class | D | rb, uvm, html, md, docx, py, pdf |
| hw | `hw = r;` `hw = w;` `hw = rw;` `hw = na;` | field | Hardware access. Writable from hardware makes it a status bit; readable to hardware makes it a control bit. | HW: R/W/RW; "status" vs "control" | ✔ readable → `hwif_out.value`; writable → `hwif_in.next` (follows it every cycle unless `we`/`wel` is set) | V | – | X | – | – | V (writable) | D "HW access" | rb, uvm, py, pdf (html via X) |

### Read side effects (`onread`)

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clear on read | `rclr;` or `onread = rclr;` | field | A read returns the value, then the field becomes 0. | RC, COR (clear on read), R/C, RCLR; with sw=rw: WRC | ✔ cleared by the read strobe | ✔ `RC` (sw=r), `WRC` (sw=rw) | – | D `r, rclr` | D | D | – (its read-modify-write can trigger it) | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| set on read | `rset;` or `onread = rset;` | field | A read returns the value, then the field becomes all 1s. | RS, SOR (set on read); with sw=rw: WRS | ✔ | ✔ `RS` / `WRS` | – | D `r, rset` | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| user read effect | `onread = ruser;` | field (must be `external`) | The effect is defined by the user. | — | – ignored, no error | – (`RO`/`RW`) | – | D (no tooltip) | D | D | – | D (+ key row, legend) | uvm, html, md, docx, pdf |

### Write side effects (`onwrite`)

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| write 1 to clear | `woclr;` or `onwrite = woclr;` | field | Each bit written 1 is cleared; bits written 0 stay. | W1C, RW1C, R/W1C, W1TC | ✔ `R & ~(D & strb)` | ✔ `W1C` | – | D `rw, woclr` | D | D | – (its read-modify-write breaks W1C) | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write 1 to set | `woset;` or `onwrite = woset;` | field | Each bit written 1 is set. | W1S, RW1S, W1TS | ✔ | ✔ `W1S` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write 1 to toggle | `onwrite = wot;` | field | Each bit written 1 is inverted. | W1T, RW1T | ✔ | ✔ `W1T` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write 0 to clear | `onwrite = wzc;` | field | Each bit written 0 is cleared. | W0C, RW0C | ✔ | ✔ `W0C` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write 0 to set | `onwrite = wzs;` | field | Each bit written 0 is set. | W0S, RW0S | ✔ | ✔ `W0S` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write 0 to toggle | `onwrite = wzt;` | field | Each bit written 0 is inverted. | W0T | ✔ | ✔ `W0T` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write clears all | `onwrite = wclr;` | field | Any write clears the whole field, whatever the data. | WC; WOC (sw=w); "write any to clear" | ✔ | ✔ `WC` (sw=rw), `WOC` (sw=w) | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| write sets all | `onwrite = wset;` | field | Any write sets the whole field to all 1s. | WS; WOS (sw=w) | ✔ | ✔ `WS` / `WOS` | – | D | D | D | – | D (+ key row, legend) | rb, uvm, html, md, docx, pdf |
| user write effect | `onwrite = wuser;` | field (must be `external`) | The effect is defined by the user. | — | ? appears to generate no software write logic, no error | – (`RW`/`WO`) | – | D (no tooltip) | D | D | – | D (+ key row, legend) | uvm, html, md, docx, pdf |

### Software strobes and pulses

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| single pulse | `singlepulse;` | field (1 bit, reset 0, sw-writable) | Writing 1 makes the field 1 for one clock cycle; then it clears itself. | SC (self-clearing), RW/SC, W1P (write 1 to pulse), "pulse" | ✔ one-cycle pulse on `hwif_out.value` | V | – | X | – | – | – | D (+ key row, legend) | rb, uvm, pdf (html via X) |
| software modified | `swmod;` | field | Output strobe when software changes the field (a write, or a read with clear/set side effect). | "write strobe", "modified" | ✔ `hwif_out.swmod` | – | – | X | – | – | – | D (+ key row, legend) | rb, pdf (html via X) |
| software accessed | `swacc;` | field | Output strobe on any software read or write of the field. | "access strobe" | ✔ `hwif_out.swacc` | – | – | X | – | – | – | D (+ key row, legend) | rb, pdf (html via X) |
| pulse on read | `rd_swacc;` (UDP) | field | Output strobe on a software read only. | "read strobe", "read pulse" | ✔ `hwif_out.rd_swacc` | – | – | X | – | – | – | D (+ key row, legend) | rb (UDP), pdf |
| pulse on write | `wr_swacc;` (UDP) | field | Output strobe on a software write only. | "write strobe", "write pulse" | ✔ `hwif_out.wr_swacc` | – | – | X | – | – | – | D (+ key row, legend) | rb (UDP), pdf |
| software write enable | `swwe;` / `swwel;` or `swwe = <ref>;` | field | Software can write only while this enable is 1 (or 0 for `swwel`). | "write lock", "WE" | ✔ `hwif_in.swwe` / `.swwel`, or the referenced signal | – | – | X | – | – | – | D (+ key row, legend) | rb, pdf (html via X) |

### Hardware control

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hardware write enable | `we;` / `wel;` or `we = <ref>;` | field | Hardware updates the field only while enabled (active high / low). | "HW WE" | ✔ `hwif_in.we` / `.wel`, or the reference | – | – | X | – | – | – | – | rb (html via X) |
| hardware set | `hwset;` or `hwset = <ref>;` | field | A hardware input sets all bits. | — | ✔ `hwif_in.hwset`; wins over hwclr | V | – | X | – | – | – | – | rb, uvm (html via X) |
| hardware clear | `hwclr;` or `hwclr = <ref>;` | field | A hardware input clears all bits. | — | ✔ `hwif_in.hwclr` | V | – | X | – | – | – | – | rb, uvm (html via X) |
| hardware bit enable / mask | `hwenable = <ref>;` / `hwmask = <ref>;` | field | Bit mask saying which bits hardware may update. | — | ✔ masks hardware writes; no hwif signal | – | – | X | – | – | – | – | rb (html via X) |
| next value | `next = <ref>;` | field | Where the field's next value comes from, instead of `hwif_in.next`. | — | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| reduction outputs | `anded;` `ored;` `xored;` | field | Output that is the AND / OR / XOR of all bits in the field. | — | ✔ `hwif_out.anded` / `.ored` / `.xored` | – | – | X | – | – | – | – | rb (html via X) |
| precedence | `precedence = hw;` (default `sw`) | field | Who wins when software and hardware write in the same cycle. | — | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| reset value | `reset = 0x5;` or `reset = <ref>;` | field | Value loaded during reset. With no reset the field has no reset. | RST, "Reset", POR value | ✔ int or reference; a reference with an async reset is ✘ | ✔ value + `has_reset` (a reference likely fails, untested) | ✔ `_reset` define, int only | D hex or link | D | D | ✔ `default`, int only | D hex or path | rb, uvm, ch, html, md, docx, py, pdf |
| reset signal | `resetsignal = <signal>;` | field | Which reset signal resets the field. | — | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| parity | `paritycheck;` | field | The field is covered by a parity check. | PAR | ✔ module output `parity_error` | – | – | X | – | – | – | – | rb (html via X) |

### Counters

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| counter | `counter;` | field | Makes the field a counter. Up, down or up/down depends on which properties are set. | CNT, CTR; often with RC (clear on read) | ✔ up adds `hwif_in.incr`, down adds `hwif_in.decr` | V | – | X | – | – | – | – | rb, uvm (html via X) |
| increment / decrement strobe | `incr = <ref>;` / `decr = <ref>;` | field (counter) | Count up / down on each pulse of the referenced signal or field. | "event count" | ✔ the reference replaces `hwif_in.incr` / `.decr` | – | – | X | – | – | – | – | rb (html via X) |
| step size | `incrvalue = 2;` / `decrvalue = <ref>;` | field (counter) | How much each pulse adds / subtracts (default 1). | — | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| variable step input | `incrwidth = 4;` / `decrwidth = 4;` | field (counter) | Hardware supplies the step on an input of this width. | — | ✔ `hwif_in.incrvalue` / `.decrvalue` | – | – | X | – | – | – | – | rb (html via X) |
| saturate | `incrsaturate;` (alias `saturate;`) / `decrsaturate;` (optionally `= value`) | field (counter) | Stop at the maximum (or value) / at 0 instead of wrapping. | SAT | ✔ no overflow/underflow when saturating | – | – | X | – | – | – | – | rb (html via X) |
| threshold | `incrthreshold = N;` (alias `threshold`) / `decrthreshold = N;` | field (counter) | Output flag when the count is ≥ N / ≤ N. | THR | ✔ `hwif_out.incrthreshold` / `.decrthreshold` | – | – | X | – | – | – | – | rb (html via X) |
| overflow / underflow | `overflow;` / `underflow;` | field (counter, not saturating) | One-cycle output when the counter wraps. | OVF / UNF | ✔ `hwif_out.overflow` / `.underflow` | – | – | X | – | – | – | – | rb (html via X) |

### Interrupts

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| interrupt (level) | `intr;` or `level intr;` | field | Interrupt field. Every bit is sticky by default and feeds the register's `intr` output. | INT, IRQ; register: ISR / STS (status), IPR (pending) | ✔ field fed from `hwif_in.next`; `hwif_out.<reg>.intr` | – | – | X | – | – | – | – | rb (html via X) |
| edge interrupt | `posedge intr;` `negedge intr;` `bothedge intr;` | field | Sets on a rising / falling / any edge of the input. | "edge", "R/E", "F/E" | ✔ edge detection, sticky | – | – | X | – | – | – | – | rb (html via X) |
| non-sticky interrupt | `nonsticky intr;` | field | Follows the input; it is not held. | "level", "live status" | ✔ follows `next`; ? edge type is ignored with nonsticky edge interrupts | – | – | X | – | – | – | – | rb (html via X) |
| sticky bit | `stickybit;` (default for `intr`) | field | Each bit is held at 1 until software clears it, usually with `woclr` or `rclr`. | LH (latch high), "sticky", RW1C | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| sticky field | `sticky;` | field | Captures the whole multi-bit value and holds it until cleared. | "capture", "latched" | ✔ | – | – | X | – | – | – | – | rb (html via X) |
| interrupt enable / mask | `enable = <ref>;` / `mask = <ref>;` | field (intr) | Which bits feed the `intr` output. | IER / IEN (enable), IMR / IMSK (mask) | ✔ applied in the `intr` OR | – | – | X | – | – | – | – | rb (html via X) |
| halt enable / mask | `haltenable = <ref>;` / `haltmask = <ref>;` | field (intr) | Same, for a second `halt` output. | — | ✔ `hwif_out.<reg>.halt` | – | – | X | – | – | – | – | rb (html via X) |

### Register-level properties

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| register width | `regwidth = 64;` (default 32) | reg | Register width in bits (a power of 2, at least 8). | — | ✔ wider registers are split into subwords | ✔ `uvm_reg::new` | ✔ C type (uintN_t) | ✔ reserved rows | – | – | ✔ (power of 2, ≥ 8) | ✔ bit drawing | rb, uvm, ch, html, py, pdf |
| access width | `accesswidth = 32;` | reg | Smallest software access width. | — | ✔ sets the bus width; wide registers must match it | ✔ map bus width | – | – | – | – | ✔ | – | rb, uvm, py |
| external | `external reg ... ;` (instance keyword) | reg, regfile, addrmap, mem | The storage is outside the generated block. | EXT | ✔ request/ack ports (`req`, `rd_ack`, `wr_ack`, ...) | n/c | n/c | n/c | n/c | n/c | n/c | n/c | rb |
| shared | `shared;` | reg | The register is shared between address maps. | — | – | – | – | X | – | – | – | – | (html via X) |
| external bus error | `errextbus;` | reg, regfile, addrmap | The external block has an error input. | — | – ignored | – | – | X | – | – | – | – | (html via X) |
| read buffering | `buffer_reads;` `rbuffer_trigger = <ref>;` (UDP) | reg | Captures a wide register in one go so it reads consistently. | "shadow", "snapshot" | ✔ | – | – | X | – | – | – | – | rb (UDP) |
| write buffering | `buffer_writes;` `wbuffer_trigger = <ref>;` (UDP) | reg | Commits a wide register in one go. | "shadow", "double-buffered" | ✔ | – | – | X | – | – | – | – | rb (UDP) |

### Data type, documentation and verification

| Property | RDL code | Applies to | Effect | Common doc abbreviations | rb | uvm | ch | html | md | docx | py | pdf | Used in |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| encoding | `encode = my_enum_t;` | field | Names each value of the field with an enum. | "enum", "values" | ✔ partly: enum typedef in the package; the hwif stays `logic` | – | – | D enum table + decoder | – | – | ✔ Python enum classes | D values inline | rb, html, py, pdf |
| signed / fixed point | `is_signed;` `intwidth = 4; fracwidth = 4;` (UDP) | field | The hwif type becomes signed / fixed point. | — | ✔ | – | – | X | – | – | – | – | rb (UDP) |
| don't compare | `dontcompare;` | field, reg, regfile, addrmap | Verification does not check read data. | "volatile", NC | – | – | – | X | – | – | – | – | (html via X) |
| don't test | `donttest;` | field, reg, regfile, addrmap | Left out of structural tests. | — | – | – | – | X | – | – | – | – | (html via X) |
| present | `ispresent = false;` | all | Removes the instance. | — | removed by the compiler | removed | removed | removed (option) | removed | regs/blocks still documented | removed | removed | all (docx differs) |
| name / description | `name = "..."; desc = "...";` | all | Readable name and description. | — | – | – | – | D | D | D | ✔ `rdl_name` / `rdl_desc` | D (desc; register name not shown) | html, md, docx, py, pdf |
| HDL path | `hdl_path = "..."; hdl_path_slice = {...};` | reg, regfile, addrmap / field, mem | Backdoor path for verification. | — | – | ✔ backdoor | – | X | – | – | – | – | uvm (html via X) |
| reserved bits | `rsvdset;` / `rsvdsetX;` | addrmap | Reserved bits read as 1 / as unknown. | RSVD, RES | – ignored | n/c | n/c | n/c | n/c | n/c | n/c | n/c | — |

## UVM access strings for combined effects

PeakRDL-uvm builds one access string from `sw` + `onread` + `onwrite`
(`PeakRDL-uvm/src/peakrdl_uvm/exporter.py:248-321`). These strings are also widely used
as abbreviations in register documents.

| RDL code | UVM / doc abbreviation | Effect |
|---|---|---|
| `sw=rw; rclr; woset;` | W1SRC | Write 1 to set, clear on read |
| `sw=rw; rclr; onwrite=wzs;` | W0SRC | Write 0 to set, clear on read |
| `sw=rw; rclr; onwrite=wset;` | WSRC | Any write sets all, clear on read |
| `sw=rw; rset; woclr;` | W1CRS | Write 1 to clear, set on read |
| `sw=rw; rset; onwrite=wzc;` | W0CRS | Write 0 to clear, set on read |
| `sw=rw; rset; onwrite=wclr;` | WCRS | Any write clears all, set on read |
| `sw=rw; rclr;` | WRC | Normal write, clear on read |
| `sw=rw; rset;` | WRS | Normal write, set on read |

Combinations this table doesn't cover get no warning. Examples:
- `rclr` together with `woclr` becomes just `W1C`.
- `sw=w` with a bitwise `onwrite` becomes `WO`.
- `ruser` / `wuser` are treated as having no side effect.

## Points to know

- **Only PeakRDL-regblock implements the behaviour in hardware.** The other tools
  document it or model it, or leave it out.
- **PeakRDL-python ignores `onread`/`onwrite`.** A field write does a
  read-modify-write. That can trigger a clear-on-read, and it breaks write-1-to-clear
  fields. Write the whole register for such fields.
- **peakrdl-pdflight (our own tool) shows every software access keyword** (0.2.0): `sw`,
  `onread`, `onwrite`, `singlepulse`, `swwe`/`swwel`, `swmod`, `swacc`, `rd_swacc`,
  `wr_swacc`, with an access key row per field table and an access legend page. It is
  also the only document exporter here that shows `hw`.
- **PeakRDL-uvm leaves out several properties.** Counter, interrupt and pulse
  properties only make the field volatile. `dontcompare`/`donttest` are not used.
- **Some regblock behaviour needs a test to confirm.** These items are marked ? above:
  - `sw = rw1`/`w1` (write-once) is not implemented and raises no error.
  - `onwrite = wuser` appears to generate no write logic.
  - With nonsticky edge interrupts, the edge type appears to be ignored.
- **The compiler enforces some exclusions:**
  - `counter` and `intr` can't both be on one field.
  - At most one from each of these groups: `rclr`/`rset`/`onread`,
    `woclr`/`woset`/`onwrite`, `we`/`wel`, `swwe`/`swwel`, `sticky`/`stickybit`,
    `enable`/`mask`, `hwenable`/`hwmask`.
  - `singlepulse` is not allowed with `woclr`/`wclr`.
  - `sticky` and `stickybit` are not allowed with `we`/`wel`.

## Main sources

- **Property definitions:**
  - `systemrdl-compiler/src/systemrdl/properties/builtin.py`
  - `systemrdl-compiler/src/systemrdl/rdltypes/builtin_enums.py`
  - `systemrdl-compiler/docs/property_reference.rst`
- **regblock:**
  - `PeakRDL-regblock/docs/props/*.rst`
  - `PeakRDL-regblock/docs/udps/*.rst`
  - `PeakRDL-regblock/src/peakrdl_regblock/field_logic/`
  - `PeakRDL-regblock/src/peakrdl_regblock/hwif/generators.py`
- **UVM access strings:** `PeakRDL-uvm/src/peakrdl_uvm/exporter.py:248-321`
- **html access text and `extra_doc_properties`:**
  `PeakRDL-html/src/peakrdl_html/templates/reg_base.html:59-67`,
  `PeakRDL-html/src/peakrdl_html/exporter.py:464-539`
- **Markdown / docx access column:**
  `PeakRDL-Markdown/src/peakrdl_markdown/exporter.py:292-341`,
  `PeakRDL-docx/src/peakrdl_docx/exporter.py:449-496`
- **python:** `PeakRDL-python/src/peakrdl_python/class_names.py`,
  `PeakRDL-python/src/peakrdl_python/lib/register_and_field.py:1136-1183`
- **pdflight:** `peakrdl-pdflight/src/peakrdl_pdflight/exporter.py:315-337`
