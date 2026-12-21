#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
rm -f results.xml Rapport_Cocotb.xlsx Rapport_Cocotb.docx
rc=0
make SIM=icarus > run.log 2>&1 || rc=$?
tail -10 run.log
if ! test -f results.xml; then exit 1; fi
report_rc=0
python3 report.py || report_rc=$?
if test -f Rapport_Cocotb.xlsx; then
    python3 report_word.py
else
    exit 1
fi
if test "$report_rc" -ne 0; then exit "$report_rc"; fi
exit "$rc"
