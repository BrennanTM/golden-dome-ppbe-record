#!/bin/sh
# Rebuilds the eight PDFs in sheets/ from their files of record. Run from the repository root.
# Needs Python 3 and Google Chrome or Chromium (set CHROME_BIN if it is not at the default macOS location).
set -e
B="python3 tools/build_companion.py"
$B sheets/golden_dome_ppbe_phase_map_v1.md golden_dome_ppbe_phase_map_v1 "0.3in 0.35in" 1.0 8.9
$B sheets/golden_dome_execution_record_v1.md golden_dome_execution_record_v1 "0.3in 0.35in" 1.0 8.9
$B sheets/golden_dome_requirements_trail_v1.md golden_dome_requirements_trail_v1 "0.4in 0.4in 0.45in" 1.05 9.3 "The Requirements Trail"
$B sheets/sm6_ppbe_instance_v1.md sm6_ppbe_instance_v1 "0.4in 0.4in 0.45in" 1.05 9.4 "Standard Missile-6"
$B sheets/golden_dome_authorities_glossary_v1.md golden_dome_authorities_glossary_v1 "0.3in 0.35in 0.4in" 1.0 9.0 "Terms of the Record"
$B sheets/golden_dome_apportionments_v2.md golden_dome_apportionments_v2 "0.3in 0.35in" 1.0 9.2
python3 tools/build_ppbe_calendar.py
python3 tools/print_page.py sheets/ppbe_calendar_v1.html sheets/ppbe_calendar_v1.pdf
python3 tools/print_page.py sheets/golden_dome_money_oversight_v4.html sheets/golden_dome_money_oversight_v4.pdf
