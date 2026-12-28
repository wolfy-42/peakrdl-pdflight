<!--------------------------------------------------------------------------------------------------

 SPDX-License-Identifier: Apache-2.0 OR MIT

 Project      : FPGA Project Template
 Author       : wolfy-42
 Created      : 2026-11-02
----------------------------------------------------------------------------------------------------
 Description  : Readme of peakrdl-pdflight.
 Updated      : 2026-12-27 / wolfy-42 - 0.2.0: software access keywords, access key row,
                access legend; tests; docs
--------------------------------------------------------------------------------------------------->

# peakrdl-pdflight

A [PeakRDL](https://github.com/SystemRDL/PeakRDL) exporter that writes a SystemRDL register map
as a PDF (with [reportlab](https://www.reportlab.com/), compacted with
[pikepdf](https://github.com/pikepdf/pikepdf)).

## Install

    pip install -e peakrdl-pdflight

## Use

    peakrdl pdflight <rdl files> -o map.pdf [--title TEXT] [--page-size letter|a4]

- `--title`: document title; default the top addrmap `name`, else its `desc`, else no title.
- `--page-size`: `letter` (default) or `a4`.

## Output

- Title page (title, top RDL file name, top name and desc, generation time), table of
  contents, PDF bookmarks. Footer: PeakRDL modules used and "Page N of M".
- Access legend page after the contents: every software side-effect keyword (`rw1`,
  `w1`, `rclr`, `rset`, `ruser`, `woclr`, `woset`, `wot`, `wzc`, `wzs`, `wzt`, `wclr`,
  `wset`, `wuser`, `singlepulse`, `swwe`, `swwel`, `swmod`, `swacc`, `rd_swacc`,
  `wr_swacc`) with its effect (`<trigger> → <result>`, e.g. `SW read → whole field
  cleared`), a short and an extended description and an RDL example (one statement per
  line, coloured).
- One numbered section per block, memory and register (`1`, `1.x`, `1.x.y`, ...); heading
  `<num> <address> <instance name> Size: <size>`; blocks and memories show
  `<start> - <last>` instead of the address; the top has no address.
- Blocks: description and a table of their children, linked to the child sections.
- Memories: description and a table with width and number of entries.
- Registers: description, a bit drawing (32 bits per row, field names where they fit
  at 4 points or more, otherwise left out) and a field table
  (Bits, Name, SW access, HW access, Reset, Description; unused bits as Reserved rows).
- SW access: the `sw` value followed by the field's software side-effect keywords, e.g.
  `rw, woclr`, `r, rclr`, `rw, rclr, woset`, `rw, swwel = top.lock_ctrl.LOCK`. A field
  table that uses any of them ends with an "Access key" row giving their short
  descriptions, plus a warning for `rw1`/`w1` or `singlepulse` combined with an
  `onwrite` value (no defined behaviour).
- Every section links up to its parent and back to the table of contents.
- Every block below the top starts on a new page; numbered headings and table of contents
  entries are dark blue.
- Hex numbers in capitals; addresses zero-padded to the widest address.

## Tests

From the `dev/tools/peakrdl` folder (needs `pdftotext` from poppler-utils):

    venv/bin/python -m unittest discover -s peakrdl-pdflight/tests -v

## Docs

`docs/peakrdl_register_properties.md` lists the SystemRDL register and field properties
and how each PeakRDL tool supports them; `docs/peakrdl_register_properties_to_doc.md`
lists the properties shown next to the software access in the documentation.

## Repository

https://github.com/wolfy-42/peakrdl-pdflight (push / pull: `git@github.com:wolfy-42/peakrdl-pdflight.git`)

## License

Apache-2.0 OR MIT, see `LICENSE` and `LICENSE-APACHE`.
