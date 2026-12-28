#--------------------------------------------------------------------------------------------------
#
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Project      : peakrdl-pdflight
# Author       : wolfy-42
# Created      : 2026-12-27
#--------------------------------------------------------------------------------------------------
# Description  : Tests of the software access text, the access key rows and the access legend.
#                Each test compiles an RDL file, writes the PDF with PdfExporter and checks the
#                text that pdftotext (poppler-utils) extracts from it.
#                Run from dev/tools/peakrdl:
#                    venv/bin/python -m unittest discover -s peakrdl-pdflight/tests -v
# Updated      : yyyy-mm-dd / author - comments
#--------------------------------------------------------------------------------------------------

import os
import shutil
import subprocess
import tempfile
import unittest

from systemrdl import RDLCompiler

from peakrdl_pdflight.exporter import ACCESS_KEYS, PdfExporter

HERE = os.path.dirname(os.path.abspath(__file__))
# regblock's UDP definitions, in the PeakRDL-regblock repo next to this one
UDP_FILE = os.path.join(HERE, "..", "..", "PeakRDL-regblock", "hdl-src", "regblock_udps.rdl")


def pdf_text(rdl_files):
    """Compile rdl_files, export the PDF and return its text with all whitespace runs (and
    non-breaking spaces) collapsed to single spaces."""
    rdlc = RDLCompiler()
    for path in rdl_files:
        rdlc.compile_file(path)
    root = rdlc.elaborate()
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "out.pdf")
        PdfExporter().export(root.top, pdf)
        text = subprocess.run(["pdftotext", pdf, "-"], stdout=subprocess.PIPE, check=True,
                              universal_newlines=True).stdout
    return " ".join(text.replace("\xa0", " ").split())


@unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (poppler-utils) not installed")
class AccessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = pdf_text([os.path.join(HERE, "access.rdl")])

    def test_legend_lists_every_keyword(self):
        legend = self.text.split("Access legend")
        self.assertGreaterEqual(len(legend), 3, "legend missing from contents or body")
        body = legend[2]
        for key, effect, short, _, example in ACCESS_KEYS:
            self.assertIn(key, body)
            self.assertIn(effect, body)
            self.assertIn(short, body)
            for statement in example.split("\n")[1:-1]:      # lines between "field {" and "}"
                self.assertIn(statement.strip(), body)

    def test_access_text(self):
        for text in ["r, rclr", "r, rset", "rw, woclr", "rw, woset", "rw, wot", "rw, wzc",
                     "rw, wzs", "rw, wzt", "rw, wclr", "rw, wset", "rw, singlepulse",
                     "rw, swwe", "rw, swwel = access_test.lock_ctrl.LOCK", "rw, swmod",
                     "rw, swacc", "rw, rclr, woset", "rw1, woclr", "r, ruser", "rw, wuser"]:
            self.assertIn(text, self.text)

    def test_key_rows_only_where_used(self):
        # effects and user_ext have side effects; lock_ctrl and plain have none
        self.assertEqual(self.text.count("Access key:"), 2)
        # legend order: rw1, w1, rclr, ... (not the order of the rows)
        self.assertIn("Access key: rw1 = readable; can be written once after reset; "
                      "w1 = write-only; can be written once after reset; "
                      "rclr = reading clears the field", self.text)
        self.assertIn("Access key: ruser = reading has a user-defined side effect", self.text)

    def test_warning(self):
        self.assertIn("Warning: F_RW1_WOCLR: rw1 with woclr has no defined behaviour.",
                      self.text)


@unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (poppler-utils) not installed")
@unittest.skipUnless(os.path.isfile(UDP_FILE), "PeakRDL-regblock not checked out next to this repo")
class AccessUdpTest(unittest.TestCase):
    def test_regblock_udps(self):
        text = pdf_text([UDP_FILE, os.path.join(HERE, "access_udp.rdl")])
        self.assertIn("r, rd_swacc", text)
        self.assertIn("w, wr_swacc", text)
        self.assertIn("Access key: rd_swacc = a software read sends a pulse to the hardware; "
                      "wr_swacc = a software write sends a pulse to the hardware", text)


if __name__ == "__main__":
    unittest.main()
