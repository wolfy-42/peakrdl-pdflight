# Software access text in the generated documentation

Paths in this file are relative to the `dev/tools/peakrdl` folder where all PeakRDL repos are checked out.

This file covers the field properties that change what a software read or write does,
or that are triggered by one. For each property it shows two things:
- **Target:** the text the documentation should show next to the field's software
  access mnemonic (`sw`).
- **Today:** what each documentation exporter shows now.

Properties with no link to software reads or writes are left out: hardware access,
counters, interrupts, reset, `encode`, and so on. For those, see
`peakrdl_register_properties.md`.

The facts about each exporter come from the source of the installed revisions:
- PeakRDL-html v2.12.2
- PeakRDL-Markdown v1.0.3
- PeakRDL-docx `f92b5a0`
- peakrdl-pdflight 0.2.0

## Target text rule

The target text uses RDL keywords, in this order, joined by `, `:

1. `sw` value: `r`, `w`, `rw`, `rw1` or `w1`
2. `onread` value, if set: `rclr`, `rset` or `ruser`
3. `onwrite` value, if set: `woclr`, `woset`, `wot`, `wzc`, `wzs`, `wzt`, `wclr`,
   `wset` or `wuser`
4. `singlepulse`, if set
5. `swwe` or `swwel`, if set
6. `swmod`, `swacc`, `rd_swacc` and `wr_swacc`, each one that is set

The boolean shortcuts give the same text as the full form. `rclr;` and `onread = rclr;`
both appear as `rclr`, because the compiler folds `rclr`/`rset` into `onread` and
`woclr`/`woset` into `onwrite`. Examples: `rw, woclr`, `r, rclr`, `rw, rclr, woset`,
`rw, singlepulse`, `rw, woclr, swmod`.

## Legend

| Mark | Meaning |
|---|---|
| ✔ shown | Shown next to `sw` in the access column, in the target form. |
| X | html shows it only in a separate Property/Value table. The property must be listed in html's `extra_doc_properties` option and set explicitly. It is never shown next to `sw`. |
| – | Not shown. |

## Table

| # | Property | RDL code | Software read / write effect | Target text (next to `sw`) | Proposed short description (shown to the reader) | html today | markdown today | docx today | pdflight today |
|---|---|---|---|---|---|---|---|---|---|
| 1 | sw = r | `sw = r;` | Read only; writes are ignored. | `r` | read-only | ✔ shown | ✔ shown | ✔ shown | ✔ shown |
| 2 | sw = w | `sw = w;` | Write only; reads return 0. | `w` | write-only | ✔ shown | ✔ shown | ✔ shown | ✔ shown |
| 3 | sw = rw | `sw = rw;` (default) | Read and write. | `rw` | readable and writable | ✔ shown | ✔ shown | ✔ shown | ✔ shown |
| 4 | sw = rw1 | `sw = rw1;` | Read; write only once after reset. | `rw1` | readable; can be written once after reset | ✔ shown | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 5 | sw = w1 | `sw = w1;` | Write only once after reset; not readable. | `w1` | write-only; can be written once after reset | ✔ shown | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 6 | clear on read | `rclr;` or `onread = rclr;` | A read returns the value, then clears the field to 0. | `<sw>, rclr` | reading clears the field | ✔ shown, tooltip "Clear on read" | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 7 | set on read | `rset;` or `onread = rset;` | A read returns the value, then sets the field to all 1s. | `<sw>, rset` | reading sets all bits of the field | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 8 | user read effect | `onread = ruser;` | A read has a user-defined effect (external field). | `<sw>, ruser` | reading has a user-defined side effect (see the description) | ✔ shown, no tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 9 | write 1 to clear | `woclr;` or `onwrite = woclr;` | Each bit written 1 is cleared; bits written 0 stay. | `<sw>, woclr` | writing 1 to a bit clears it, writing 0 leaves it unchanged | ✔ shown, tooltip "Bitwise write 1 to clear" | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 10 | write 1 to set | `woset;` or `onwrite = woset;` | Each bit written 1 is set. | `<sw>, woset` | writing 1 to a bit sets it, writing 0 leaves it unchanged | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 11 | write 1 to toggle | `onwrite = wot;` | Each bit written 1 is inverted. | `<sw>, wot` | writing 1 to a bit toggles it, writing 0 leaves it unchanged | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 12 | write 0 to clear | `onwrite = wzc;` | Each bit written 0 is cleared. | `<sw>, wzc` | writing 0 to a bit clears it, writing 1 leaves it unchanged | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 13 | write 0 to set | `onwrite = wzs;` | Each bit written 0 is set. | `<sw>, wzs` | writing 0 to a bit sets it, writing 1 leaves it unchanged | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 14 | write 0 to toggle | `onwrite = wzt;` | Each bit written 0 is inverted. | `<sw>, wzt` | writing 0 to a bit toggles it, writing 1 leaves it unchanged | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 15 | write clears all | `onwrite = wclr;` | Any write clears the whole field, whatever the data. | `<sw>, wclr` | any write clears the field | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 16 | write sets all | `onwrite = wset;` | Any write sets the whole field to all 1s. | `<sw>, wset` | any write sets all bits of the field | ✔ shown, with tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 17 | user write effect | `onwrite = wuser;` | A write has a user-defined effect (external field). | `<sw>, wuser` | writing has a user-defined side effect (see the description) | ✔ shown, no tooltip | ✔ shown | ✔ shown | ✔ shown, in key row and legend |
| 18 | single pulse | `singlepulse;` | Writing 1 gives a one-cycle pulse, then the field clears itself (reads back 0). | `<sw>, singlepulse` | write 1 to trigger; the bit clears itself and reads as 0 | X | – | – | ✔ shown, in key row and legend |
| 19 | software write enable | `swwe;` or `swwe = <ref>;` | Software writes take effect only while the enable is 1. | `<sw>, swwe` | writes take effect only while the write enable is high | X | – | – | ✔ shown, in key row and legend |
| 20 | software write enable, active low | `swwel;` or `swwel = <ref>;` | Software writes take effect only while the enable is 0. | `<sw>, swwel` | writes take effect only while the write enable is low | X | – | – | ✔ shown, in key row and legend |
| 21 | software modified strobe | `swmod;` | Strobe to hardware when software changes the field (a write, or a read with `rclr`/`rset`). | `<sw>, swmod` | a software change of the field sends a pulse to the hardware | X | – | – | ✔ shown, in key row and legend |
| 22 | software access strobe | `swacc;` | Strobe to hardware on any software read or write. | `<sw>, swacc` | any software read or write sends a pulse to the hardware | X | – | – | ✔ shown, in key row and legend |
| 23 | read strobe | `rd_swacc;` (regblock UDP) | Strobe to hardware on a software read only. | `<sw>, rd_swacc` | a software read sends a pulse to the hardware | X | – | – | ✔ shown, in key row and legend |
| 24 | write strobe | `wr_swacc;` (regblock UDP) | Strobe to hardware on a software write only. | `<sw>, wr_swacc` | a software write sends a pulse to the hardware | X | – | – | ✔ shown, in key row and legend |

## What is missing today

- **html, markdown and docx** already show the `sw`, `onread` and `onwrite` part of
  the target text. They do not show `singlepulse`, `swwe`/`swwel` or the strobes next
  to `sw`. html can show those only in a separate table, through
  `extra_doc_properties`.
- **peakrdl-pdflight** (0.2.0) shows the full target text in its "SW access" column, an
  "Access key" row with the short descriptions at the end of each field table that uses
  a keyword, and an access legend page with all keywords, extended descriptions and RDL
  examples. Code: `access_items()`, `field_table()` and `access_legend()` in
  `peakrdl-pdflight/src/peakrdl_pdflight/exporter.py`.

## Sources

- html:
  - `PeakRDL-html/src/peakrdl_html/templates/reg_base.html:59-67`
  - `PeakRDL-html/src/peakrdl_html/exporter.py:464-539`
- markdown: `PeakRDL-Markdown/src/peakrdl_markdown/exporter.py:313-319`
- docx: `PeakRDL-docx/src/peakrdl_docx/exporter.py:470-474`
- pdflight: `peakrdl-pdflight/src/peakrdl_pdflight/exporter.py` (`ACCESS_KEYS`, `access_items()`, `field_table()`, `access_legend()`)
