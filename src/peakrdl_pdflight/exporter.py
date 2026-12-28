#--------------------------------------------------------------------------------------------------
#
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Project      : FPGA Project Template
# Author       : wolfy-42
# Created      : 2026-11-02
#--------------------------------------------------------------------------------------------------
# Description  : PdfExporter: writes a compiled SystemRDL register map as a PDF with reportlab.
#                Layout: title page, table of contents, then one numbered section per
#                addrmap/regfile/mem/register (top = 1, children 1.x, 1.x.y, ...).
#                Headings: top "<num> <name> Size: <size>", blocks/memories
#                "<num> <start> - <last> <name> Size: <size>", registers
#                "<num> <address> <name> Size: <size>", with the up / back-to-top links at the
#                right end. Blocks list their children in a linked table, memories show their
#                width and entries, registers show a bit drawing and a field table.
#                All hex numbers use capital digits; addresses are padded to the widest one.
#                Header: title; footer: PeakRDL modules used (left), "Page N of M" (right).
# Updated      : 2026-11-03 / wolfy-42 - links now jump to the right page (pages are no longer held
#                back); title page with file name, name, desc and generation time, centred;
#                footer with the modules; start - last address on block headings; links on
#                the heading line; field names in the bit drawing only where they fit; numbered headings and
#                the title page title/name/desc in dark blue
#                2026-11-03 / wolfy-42 - 0.1.1: every block (addrmap/regfile below the top) starts on a
#                new page; table of contents entries in dark blue
#                2026-11-18 / PR - 0.1.2: written with object streams (pikepdf): about 60% smaller
#                2026-12-27 / wolfy-42 - 0.2.0: the SW access column lists the software access
#                keywords (sw, onread, onwrite, singlepulse, swwe/swwel, swmod, swacc,
#                rd_swacc, wr_swacc); every field table that uses one ends with an access key
#                row; an access legend page after the contents explains all of them (Effect
#                column "<trigger> → <result>", RDL examples one statement per line, coloured)
#--------------------------------------------------------------------------------------------------

import datetime
import io
import os
from importlib.metadata import version
from xml.sax.saxutils import escape

import pikepdf
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle, XPreformatted)
from reportlab.platypus.tableofcontents import TableOfContents
from systemrdl.node import AddressableNode, MemNode, RegNode
from systemrdl.rdltypes import NoValue

PAGE_SIZES = {"letter": letter, "a4": A4}
MARGIN = 0.75 * inch
LINK_COLOR = "#1F4E9E"
HEAD_COLOR = colors.darkblue     # numbered headings and TOC entries, title page title/name/desc
FONT, BOLD = "Helvetica", "Helvetica-Bold"

# look of every table: thin grid, grey bold header row, small font
TABLE_STYLE = TableStyle([
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
    ("FONTNAME", (0, 0), (-1, 0), BOLD),
    ("FONTNAME", (0, 1), (-1, -1), FONT),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
])


def hx(value, digits=0):
    """Hex with capital digits and a 0x prefix, zero-padded to digits."""
    return "0x%0*X" % (digits, value)


def prop_text(node, prop):
    """The name or desc property as one line of text, "" if it is not set (never the default
    instance name)."""
    value = node.get_property(prop, default=None)
    return " ".join(value.split()) if value else ""


# Software access keywords explained in the access key rows and the access legend, in legend
# order: (keyword, effect "<trigger> → <result>", short description, extended description,
# RDL example with one statement per line). Plain r, w and rw need no explanation and are not
# listed.
ACCESS_KEYS = [
    ("rw1", "SW write → field changes, only the first write after reset",
     "readable; can be written once after reset",
     "Software can read the field and can write it only once after reset; later writes "
     "are ignored until the next reset. Set with sw = rw1.",
     "field {\n" "    sw = rw1;\n" "    hw = r;\n" "} CFG[7:0];"),
    ("w1", "SW write → field changes, only the first write after reset",
     "write-only; can be written once after reset",
     "Software can write the field only once after reset and cannot read it (reads return"
     " 0). Set with sw = w1.",
     "field {\n" "    sw = w1;\n" "    hw = r;\n" "} KEY[31:0];"),
    ("rclr", "SW read → whole field cleared",
     "reading clears the field",
     "A software read returns the current value, then the field is cleared to 0. Typical "
     "for status bits and event counters that clear when read. Needs a readable field (sw"
     " = r or rw). Same as onread = rclr.",
     "field {\n" "    sw = r;\n" "    hw = w;\n" "    rclr;\n" "} ERR_CNT[7:0];"),
    ("rset", "SW read → whole field set to all 1s",
     "reading sets all bits of the field",
     "A software read returns the current value, then every bit of the field is set to 1."
     " Needs a readable field. Same as onread = rset.",
     "field {\n" "    sw = r;\n" "    hw = w;\n" "    rset;\n" "} BUSY[0:0];"),
    ("ruser", "SW read → user logic outside the register block",
     "reading has a user-defined side effect (see the description)",
     "A software read has a side effect that is implemented by the user's own logic "
     "outside the generated register block; the field description says what it is. Only "
     "allowed on a field of an external register.",
     "field {\n" "    sw = r;\n" "    hw = w;\n" "    onread = ruser;\n" "} POP[31:0];"),
    ("woclr", "SW write → bits written 1 are cleared",
     "writing 1 to a bit clears it, writing 0 leaves it unchanged",
     "Each bit written with 1 is cleared to 0; each bit written with 0 keeps its value "
     "(W1C). The usual way to acknowledge sticky status and interrupt bits. Needs a "
     "writable field. Same as onwrite = woclr.",
     "field {\n" "    sw = rw;\n" "    hw = w;\n" "    level intr;\n" "    woclr;\n" "} DONE[0:0];"),
    ("woset", "SW write → bits written 1 are set",
     "writing 1 to a bit sets it, writing 0 leaves it unchanged",
     "Each bit written with 1 is set to 1; each bit written with 0 keeps its value (W1S)."
     " Needs a writable field. Same as onwrite = woset.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    woset;\n" "} START[0:0];"),
    ("wot", "SW write → bits written 1 change state",
     "writing 1 to a bit toggles it, writing 0 leaves it unchanged",
     "Each bit written with 1 changes state (0 becomes 1, 1 becomes 0) and keeps the new "
     "value; each bit written with 0 keeps its value (W1T). It is not a pulse. Needs a "
     "writable field.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    onwrite = wot;\n" "} LED[3:0];"),
    ("wzc", "SW write → bits written 0 are cleared",
     "writing 0 to a bit clears it, writing 1 leaves it unchanged",
     "Each bit written with 0 is cleared to 0; each bit written with 1 keeps its value "
     "(W0C). Needs a writable field.",
     "field {\n" "    sw = rw;\n" "    hw = w;\n" "    onwrite = wzc;\n" "} FLAGS[7:0];"),
    ("wzs", "SW write → bits written 0 are set",
     "writing 0 to a bit sets it, writing 1 leaves it unchanged",
     "Each bit written with 0 is set to 1; each bit written with 1 keeps its value (W0S)."
     " Needs a writable field.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    onwrite = wzs;\n" "} MASK[7:0];"),
    ("wzt", "SW write → bits written 0 change state",
     "writing 0 to a bit toggles it, writing 1 leaves it unchanged",
     "Each bit written with 0 changes state (0 becomes 1, 1 becomes 0) and keeps the new "
     "value; each bit written with 1 keeps its value (W0T). Needs a writable field.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    onwrite = wzt;\n" "} POL[3:0];"),
    ("wclr", "SW write → whole field cleared",
     "any write clears the field",
     "Any software write clears the whole field to 0, whatever data is written (WC). "
     "Needs a writable field.",
     "field {\n" "    sw = rw;\n" "    hw = w;\n" "    onwrite = wclr;\n" "} HIST[15:0];"),
    ("wset", "SW write → whole field set to all 1s",
     "any write sets all bits of the field",
     "Any software write sets every bit of the field to 1, whatever data is written (WS)."
     " Needs a writable field.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    onwrite = wset;\n" "} ARM[0:0];"),
    ("wuser", "SW write → user logic outside the register block",
     "writing has a user-defined side effect (see the description)",
     "A software write has a side effect that is implemented by the user's own logic "
     "outside the generated register block; the field description says what it is. Only "
     "allowed on a field of an external register.",
     "field {\n" "    sw = w;\n" "    hw = r;\n" "    onwrite = wuser;\n" "} PUSH[31:0];"),
    ("singlepulse", "SW write of 1 → one-cycle pulse to HW, field back to 0",
     "write 1 to trigger; the bit clears itself and reads as 0",
     "Writing 1 sets the bit for one clock cycle, then it clears itself, giving the "
     "hardware a one-cycle pulse; the bit reads back as 0. The field must be 1 bit wide "
     "with reset 0.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    singlepulse;\n" "} SOFT_RST[0:0] = 0;"),
    ("swwe", "HW signal or another field → allows SW writes while 1",
     "writes take effect only while the write enable is high",
     "Software writes change the field only while the write enable is 1; at other times "
     "they are ignored. Reads are not affected. swwe; adds a hardware input that drives "
     "the enable; swwe = <field or signal>; uses that 1-bit field or signal instead "
     "(shown after the keyword).",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    swwe = lock_ctrl.UNLOCK;\n" "} MODE[3:0];"),
    ("swwel", "HW signal or another field → allows SW writes while 0",
     "writes take effect only while the write enable is low",
     "Software writes change the field only while the write enable is 0, for example "
     "while a LOCK bit is clear; at other times they are ignored. Reads are not affected."
     " swwel; adds a hardware input; swwel = <field or signal>; uses that 1-bit field or "
     "signal instead.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    swwel = lock_ctrl.LOCK;\n" "} MODE[3:0];"),
    ("swmod", "SW write, or SW read with rclr/rset → one-cycle strobe to HW",
     "a software change of the field sends a pulse to the hardware",
     "The hardware gets a one-cycle strobe whenever software changes the field: a write, "
     "or a read that clears or sets it. What software reads or writes is not affected.",
     "field {\n" "    sw = rw;\n" "    hw = r;\n" "    swmod;\n" "} CMD[7:0];"),
    ("swacc", "SW read or SW write → one-cycle strobe to HW",
     "any software read or write sends a pulse to the hardware",
     "The hardware gets a one-cycle strobe on every software read or write of the field, "
     "for example to pop a FIFO or count accesses. What software sees is not affected.",
     "field {\n" "    sw = r;\n" "    hw = w;\n" "    swacc;\n" "} STATUS[7:0];"),
    ("rd_swacc", "SW read → one-cycle strobe to HW",
     "a software read sends a pulse to the hardware",
     "The hardware gets a one-cycle strobe on every software read of the field, but not "
     "on writes. A PeakRDL-regblock user-defined property: compile regblock_udps.rdl with"
     " the design.",
     "field {\n" "    sw = r;\n" "    hw = w;\n" "    rd_swacc;\n" "} RX_DATA[31:0];"),
    ("wr_swacc", "SW write → one-cycle strobe to HW",
     "a software write sends a pulse to the hardware",
     "The hardware gets a one-cycle strobe on every software write of the field, but not "
     "on reads. A PeakRDL-regblock user-defined property: compile regblock_udps.rdl with "
     "the design.",
     "field {\n" "    sw = w;\n" "    hw = r;\n" "    wr_swacc;\n" "} TX_DATA[31:0];"),
]
ACCESS_SHORT = {key: short for key, _, short, _, _ in ACCESS_KEYS}

# boolean or reference properties shown after onread/onwrite, in this order
ACCESS_PROPS = ["singlepulse", "swwe", "swwel", "swmod", "swacc", "rd_swacc", "wr_swacc"]


# colours of the RDL examples in the access legend
RDL_KEYWORD, RDL_PROP, RDL_VALUE = "#00008B", "#8B008B", "#006400"


def rdl_markup(example):
    """RDL example (one statement per line) as XPreformatted markup: "field {" and "}" dark
    blue bold, property names dark magenta, values dark green, the instance name and bit
    range black bold; indentation and line breaks are kept."""
    def font(color, text, bold=False):
        text = escape(text)
        return '<font color="%s">%s</font>' % (color, "<b>%s</b>" % text if bold else text)

    def assignment(left, right, left_markup):
        # "left = right;" or "left;"
        if right is None:
            return left_markup(left) + ";"
        return left_markup(left) + " = " + font(RDL_VALUE, right) + ";"

    lines = []
    for line in example.split("\n"):
        indent, body = line[:len(line) - len(line.lstrip())], line.strip().rstrip(";")
        left, _, right = body.partition(" = ")
        if body == "field {":
            lines.append(font(RDL_KEYWORD, "field {", bold=True))
        elif body.startswith("} "):          # "} NAME[msb:lsb]" with an optional "= reset"
            lines.append(font(RDL_KEYWORD, "}", bold=True) + " " + assignment(
                left[2:], right or None, lambda t: "<b>%s</b>" % escape(t)))
        else:                                # "prop = value", "prop" or "level intr"
            lines.append(indent + assignment(left, right or None,
                                             lambda t: font(RDL_PROP, t)))
    return "\n".join(lines)


def ref_text(value):
    """Path of a reference value: a node (field, signal) or a property reference (node->prop)."""
    if hasattr(value, "get_path"):
        return value.get_path()
    return "%s->%s" % (value.node.get_path(), value.name)


def access_items(field):
    """(keyword, text) for every software access keyword of field, in display order: the sw
    value, onread, onwrite, then ACCESS_PROPS. text is the keyword, or "keyword = path" for a
    property given by a reference."""
    items = [(field.get_property("sw").name,) * 2]
    for prop in ("onread", "onwrite"):        # no default: picks up rclr/rset/woclr/woset too
        value = field.get_property(prop)
        if value is not None:
            items.append((value.name,) * 2)
    for prop in ACCESS_PROPS:                 # default False: safe for unknown regblock UDPs
        value = field.get_property(prop, default=False)
        if value is True or value is NoValue:   # NoValue: bare UDP assignment ("rd_swacc;")
            items.append((prop, prop))
        elif value is not False and value is not None:
            items.append((prop, "%s = %s" % (prop, ref_text(value))))
    return items


def access_warnings(field):
    """Warnings for keyword combinations with no defined behaviour."""
    sw, onwrite = field.get_property("sw").name, field.get_property("onwrite")
    if onwrite is None:
        return []
    found = []
    if sw in ("rw1", "w1"):
        found.append("%s with %s" % (sw, onwrite.name))
    if field.get_property("singlepulse"):
        found.append("singlepulse with %s" % onwrite.name)
    return ["Warning: %s: %s has no defined behaviour." % (field.inst_name, f) for f in found]


def compact(pdf_data, path):
    """Write the PDF in pdf_data (a file object) to path with object streams (PDF 1.5).
    reportlab compresses the page contents but writes every other object (links, bookmarks,
    page dictionaries) and the cross-reference table as plain text, which in a large map is
    most of the file."""
    with pikepdf.open(pdf_data) as pdf:
        pdf.save(path, object_stream_mode=pikepdf.ObjectStreamMode.generate)


# PeakRDL modules named in the footer, with their installed versions
MODULES = ["peakrdl-cli", "systemrdl-compiler", "peakrdl-pdflight"]


class TotalCanvas(canvas.Canvas):
    """Canvas that, when the document is saved, defines the form "total" holding the page
    count. Every footer places that form after "Page N of ", so the count is known on every page
    although it is only known at the end."""
    def save(self):
        self.beginForm("total")
        self.setFont(FONT, 8)
        self.setFillColor(colors.grey)
        self.drawString(0, 0, str(self._pageNumber - 1))
        self.endForm()
        canvas.Canvas.save(self)


class Doc(BaseDocTemplate):
    """Document that turns every heading into a PDF bookmark and a table of contents entry, and
    draws the header and footer on every page."""
    title_text, footer_text, total = "", "", 0

    def _endBuild(self):
        self.total = self.page          # page count of this pass, used to place the next footer
        BaseDocTemplate._endBuild(self)

    def decorate(self, canv, doc):
        width, height = self.pagesize
        canv.saveState()
        canv.setFont(FONT, 8)
        canv.setFillColor(colors.grey)
        if self.title_text:
            canv.drawString(MARGIN, height - MARGIN / 2, self.title_text)
        canv.drawString(MARGIN, MARGIN / 2, self.footer_text)
        # "Page N of " right-aligned in front of the form "total" (defined by TotalCanvas)
        right = width - MARGIN - stringWidth(str(self.total or 1), FONT, 8)
        canv.drawRightString(right, MARGIN / 2, "Page %d of " % canv.getPageNumber())
        canv.translate(right, MARGIN / 2)
        canv.doForm("total")
        canv.restoreState()

    def afterFlowable(self, flowable):
        key = getattr(flowable, "toc_key", None)
        if key:
            self.canv.addOutlineEntry(flowable.toc_text, key, flowable.toc_level,
                                      closed=flowable.toc_level > 0)
            self.notify("TOCEntry", (flowable.toc_level, escape(flowable.toc_text), self.page, key))


class PdfExporter:
    def export(self, top_node, path, title=None, page_size="letter"):
        """Write the register map below top_node (an AddrmapNode) as a PDF to path."""
        if title is None:
            title = prop_text(top_node, "name") or prop_text(top_node, "desc")

        # address digits: enough for the widest absolute address in the map
        nodes = [n for n in top_node.descendants(unroll=True) if isinstance(n, AddressableNode)]
        self.digits = len("%X" % max([n.absolute_address for n in nodes] + [0]))

        # reportlab writes to memory (only its final pass saves); compact() writes the file
        pdf_data = io.BytesIO()
        doc = Doc(pdf_data, pagesize=PAGE_SIZES[page_size], leftMargin=MARGIN, rightMargin=MARGIN,
                  topMargin=MARGIN, bottomMargin=MARGIN, title=title, author="")
        doc.addPageTemplates([PageTemplate(id="page", onPage=doc.decorate, frames=[
            Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="frame")])])
        doc.title_text = title
        doc.footer_text = ", ".join("%s %s" % (m, version(m)) for m in MODULES)
        self.width = doc.width

        base = getSampleStyleSheet()
        self.body = ParagraphStyle("body", parent=base["BodyText"], fontName=FONT, fontSize=9)
        self.cell = ParagraphStyle("cell", fontName=FONT, fontSize=8, leading=10)
        self.key_style = ParagraphStyle("key", fontName=FONT, fontSize=7, leading=9)
        self.head_cell = ParagraphStyle("head_cell", fontName=BOLD, fontSize=8, leading=10)
        self.code_style = ParagraphStyle("code", fontName="Courier", fontSize=7, leading=9)
        self.links_style = ParagraphStyle("links", fontName=FONT, fontSize=7, alignment=2)
        self.heads = [ParagraphStyle("h%d" % i, parent=base["Heading%d" % (i + 1)], fontName=BOLD,
                                     fontSize=size, leading=size * 1.25, keepWithNext=1,
                                     spaceBefore=0, spaceAfter=0, textColor=HEAD_COLOR)
                      for i, size in enumerate([16, 13, 11, 10])]
        contents_style = ParagraphStyle("contents", parent=self.heads[0], textColor=colors.black)
        toc = TableOfContents()
        toc.levelStyles = [ParagraphStyle("toc%d" % i, fontName=FONT, fontSize=9, leading=12,
                                          leftIndent=12 * i, firstLineIndent=0,
                                          textColor=HEAD_COLOR)
                           for i in range(8)]

        # title page, centred on the page: title, top rdl file name, top name and desc (each
        # text only once), generation time
        lines, shown = [], set()
        if title:
            lines.append(Paragraph(escape(title), ParagraphStyle("title", parent=base["Title"],
                                                                 textColor=HEAD_COLOR)))
            shown.add(title)
        center = ParagraphStyle("center", parent=self.body, fontSize=12, leading=16,
                                alignment=1, spaceAfter=8)
        blue = ParagraphStyle("center_blue", parent=center, textColor=HEAD_COLOR)
        lines.append(Paragraph(escape(os.path.basename(top_node.inst.def_src_ref.path)), center))
        for prop in ("name", "desc"):
            text = prop_text(top_node, prop)
            if text and text not in shown:
                lines.append(Paragraph(escape(text), blue))
                shown.add(text)
        lines.append(Paragraph("Generated: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                               center))
        block = sum(p.wrap(doc.width, doc.height)[1] + p.style.spaceBefore + p.style.spaceAfter
                    for p in lines)
        self.story = [Spacer(1, max((doc.height - block) / 2 - 12, 0))] + lines + [PageBreak()]

        self.story += [Paragraph('<a name="toc"/>Contents', contents_style), toc, PageBreak()]
        self.story += self.access_legend() + [PageBreak()]
        self.section(top_node, "1", None, 0)
        doc.multiBuild(self.story, canvasmaker=TotalCanvas)
        pdf_data.seek(0)
        compact(pdf_data, path)

    def access_legend(self):
        """The unnumbered "Access legend" section: an intro and a table of every keyword in
        ACCESS_KEYS with its short and extended description and an RDL example. It is a
        table of contents entry and a bookmark (key "legend") like the numbered sections."""
        heading = Paragraph('<a name="legend"/>Access legend', self.heads[0])
        heading.toc_key, heading.toc_text, heading.toc_level = "legend", "Access legend", 0
        intro = Paragraph(
            "The SW access column of each field table shows the field's software access "
            "(sw) followed by the keywords of its software side effects, in this order: "
            "onread, onwrite, singlepulse, swwe/swwel, swmod, swacc, rd_swacc, wr_swacc. A "
            "property given by a reference also shows the referenced field or signal, e.g. "
            "swwel = lock_ctrl.LOCK. Plain r (read-only), w (write-only) and rw (readable "
            "and writable) are not explained. The Effect column says what triggers the "
            "keyword (a software read or write, or a hardware signal) and what it changes. "
            "Every field table that uses a keyword below ends with an Access key row that "
            "repeats its short description.", self.body)
        rows = [["Keyword", "Effect", "Description", "RDL example"]]
        for key, effect, short, extended, example in ACCESS_KEYS:
            rows.append([Paragraph("<b>%s</b>" % key, self.cell),
                         Paragraph(escape(effect), self.cell),
                         Paragraph("<b>%s</b><br/>%s" % (escape(short), escape(extended)),
                                   self.cell),
                         XPreformatted(rdl_markup(example), self.code_style)])
        return [heading, Spacer(1, 6), intro, Spacer(1, 6),
                self.table(rows, [0.8 * inch, 1.5 * inch, None, 2.3 * inch])]

    def addr(self, node):
        return hx(node.absolute_address, self.digits)

    def link(self, key, label):
        return '<a href="#%s" color="%s">%s</a>' % (key, LINK_COLOR, escape(label))

    def section(self, node, num, parent_key, level):
        """Add the numbered section of node, then (for blocks) the sections of its children."""
        key = "s" + num.replace(".", "_")
        name, size = node.get_path_segment(), hx(node.size)
        if parent_key is None:
            head = "%s %s Size: %s" % (num, node.inst_name, size)
        elif isinstance(node, RegNode):
            head = "%s %s %s Size: %s" % (num, self.addr(node), name, size)
        else:
            last = hx(node.absolute_address + node.size - 1, self.digits)
            head = "%s %s - %s %s Size: %s" % (num, self.addr(node), last, name, size)

        # heading line: heading text on the left, up / back to top links at the right end
        links = [self.link(parent_key, "up")] if parent_key else []
        links = Paragraph(" &nbsp; ".join(links + [self.link("toc", "back to top")]),
                          self.links_style)
        heading = Table([[Paragraph('<a name="%s"/>%s' % (key, escape(head)),
                                    self.heads[min(level, 3)]), links]],
                        colWidths=[self.width - 1.1 * inch, 1.1 * inch], hAlign="LEFT")
        heading.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                     ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                     ("TOPPADDING", (0, 0), (-1, -1), 0),
                                     ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        heading.spaceBefore, heading.keepWithNext = 10, 1
        heading.toc_key, heading.toc_text, heading.toc_level = key, head, level
        flow = [heading]
        desc = prop_text(node, "desc")
        if desc:
            flow.append(Paragraph(escape(desc), self.body))

        if isinstance(node, RegNode):
            flow += [self.reg_drawing(node), self.field_table(node)]
            self.story.append(KeepTogether(flow))
            return
        if isinstance(node, MemNode):
            flow.append(self.table([["Width (bits)", "Entries"],
                                    [str(node.get_property("memwidth")),
                                     hx(node.get_property("mementries"))]], [1.2 * inch] * 2))
            self.story.append(KeepTogether(flow))
            return

        # addrmap / regfile: starts on a new page (except the top, which follows the contents);
        # then a table of the children, each linked to its own section
        if level > 0:
            self.story.append(PageBreak())
        children = [c for c in node.children(unroll=True) if isinstance(c, AddressableNode)]
        rows = [["Address", "Identifier", "Size", "Description"]]
        for i, child in enumerate(children, 1):
            child_key = "s" + ("%s.%d" % (num, i)).replace(".", "_")
            rows.append([self.addr(child),
                         Paragraph(self.link(child_key, child.get_path_segment()), self.cell),
                         hx(child.size), Paragraph(escape(prop_text(child, "desc")), self.cell)])
        if children:
            flow.append(self.table(rows, [1.1 * inch, 1.6 * inch, 0.9 * inch, None]))
        self.story += flow
        for i, child in enumerate(children, 1):
            self.section(child, "%s.%d" % (num, i), key, level + 1)

    def table(self, rows, col_widths):
        """A table filling the page width (a None column width takes the rest)."""
        rest = self.width - sum(w for w in col_widths if w)
        table = Table(rows, colWidths=[w or rest for w in col_widths], repeatRows=1, hAlign="LEFT")
        table.setStyle(TABLE_STYLE)
        return table

    def segments(self, reg):
        """(msb, lsb, field) for the fields and unused bit ranges (field None), highest first."""
        result, bit = [], reg.get_property("regwidth") - 1
        for field in sorted(reg.fields(), key=lambda f: f.msb, reverse=True):
            if field.msb < bit:
                result.append((bit, field.msb + 1, None))
            result.append((field.msb, field.lsb, field))
            bit = field.lsb - 1
        if bit >= 0:
            result.append((bit, 0, None))
        return result

    def reg_drawing(self, reg):
        """Bit layout: rows of 32 bits (highest row on top), one box per field, bit numbers
        above the box edges, unused bits grey. Each field box shows the field name, in the
        largest font from 7 down to 4 points that fits; a name that does not fit even at 4
        points is left out (it is in the field table below)."""
        regwidth = reg.get_property("regwidth")
        bit_w, box_h, label_h = self.width / 32, 16, 9
        row_h = box_h + label_h + 4
        rows = list(range(regwidth - 1, -1, -32))
        drawing = Drawing(self.width, row_h * len(rows))
        for r, row_hi in enumerate(rows):
            row_lo = max(row_hi - 31, 0)
            y = row_h * (len(rows) - 1 - r) + 2
            for msb, lsb, field in self.segments(reg):
                hi, lo = min(msb, row_hi), max(lsb, row_lo)
                if hi < lo:
                    continue
                x, w = (row_hi - hi) * bit_w, (hi - lo + 1) * bit_w
                drawing.add(Rect(x, y, w, box_h, strokeColor=colors.black, strokeWidth=0.5,
                                 fillColor=colors.white if field else colors.lightgrey))
                drawing.add(String(x + 1, y + box_h + 2, str(hi), fontName=FONT, fontSize=6))
                if lo != hi:
                    drawing.add(String(x + w - 1, y + box_h + 2, str(lo), fontName=FONT,
                                       fontSize=6, textAnchor="end"))
                if field:
                    size = 7.0
                    while stringWidth(field.inst_name, FONT, size) > w - 2 and size > 4:
                        size -= 0.5
                    if stringWidth(field.inst_name, FONT, size) <= w - 2:
                        drawing.add(String(x + w / 2, y + 5, field.inst_name, fontName=FONT,
                                           fontSize=size, textAnchor="middle"))
        return drawing

    def field_table(self, reg):
        """Field table: Bits, Name, SW access, HW access, Reset, Description; unused bits as
        Reserved rows. The SW access text wraps only between keywords; the column is widened
        when one keyword does not fit. Ends with an access key row when a keyword from
        ACCESS_KEYS (or a warning) appears in the table."""
        # header cells as paragraphs, so "HW access" wraps in its narrow column
        rows = [[Paragraph(h, self.head_cell)
                 for h in ("Bits", "Name", "SW access", "HW access", "Reset", "Description")]]
        used, warnings, widest = set(), [], 0
        for msb, lsb, field in self.segments(reg):
            bits = "[%d:%d]" % (msb, lsb) if msb != lsb else "[%d]" % msb
            if field is None:
                rows.append([bits, "Reserved", "", "", "", ""])
                continue
            reset = field.get_property("reset")
            if isinstance(reset, int):
                reset = hx(reset, (field.width + 3) // 4)
            elif reset is not None:
                reset = reset.get_path()            # reset given by a reference to another node
            name, desc = prop_text(field, "name"), prop_text(field, "desc")
            text = desc if name == desc else " ".join(t for t in (name, desc) if t)
            text = escape(text)
            encode = field.get_property("encode")
            if encode:
                values = escape(", ".join("%s = %s" % (hx(m.value), m.name) for m in encode))
                text = text + "<br/>" + values if text else values
            # SW access: keywords joined by ", "; spaces inside one item ("swwel = x.LOCK")
            # are non-breaking, so a line only breaks between keywords
            items = access_items(field)
            used.update(key for key, _ in items)
            widest = max([widest] + [stringWidth(t + ",", FONT, 8) for _, t in items])
            access = ", ".join(escape(t).replace(" ", "&nbsp;") for _, t in items)
            warnings += access_warnings(field)
            rows.append([bits, Paragraph(escape(field.inst_name), self.cell),
                         Paragraph(access, self.cell), field.get_property("hw").name,
                         reset or "", Paragraph(text, self.cell)])

        # access key row: short descriptions of the keywords used, in legend order, then warnings
        key = ["%s = %s" % (k, ACCESS_SHORT[k]) for k, _, _, _, _ in ACCESS_KEYS if k in used]
        lines = (["Access key: " + "; ".join(key)] if key else []) + warnings
        if lines:
            rows.append([Paragraph("<br/>".join(escape(t) for t in lines), self.key_style)]
                        + [""] * 5)

        # SW access 1.2", wider if a single keyword (+ 12 pt cell padding) does not fit
        sw_width = max(1.2 * inch, widest + 13)
        table = self.table(rows, [0.7 * inch, 1.3 * inch, sw_width, 0.6 * inch, 0.9 * inch, None])
        if lines:
            table.setStyle(TableStyle([("SPAN", (0, -1), (-1, -1))]))
        return table
