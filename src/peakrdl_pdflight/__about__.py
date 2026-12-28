#--------------------------------------------------------------------------------------------------
#
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Project      : FPGA Project Template
# Author       : wolfy-42
# Created      : 2026-11-18
#--------------------------------------------------------------------------------------------------
# Description  : The version of peakrdl-pdflight, the single place it is set. pyproject.toml reads
#                it from here at build time (it is a plain string so that no import is needed),
#                and the package exposes it as peakrdl_pdflight.__version__.
# Updated      : yyyy-mm-dd / author - comments
#--------------------------------------------------------------------------------------------------

__version__ = "0.2.0"
