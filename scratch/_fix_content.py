#!/usr/bin/env python3
"""Apply all content fixes to generate_report_p1.py and generate_report_p2.py"""
import re

# ─────────────────── P1 ───────────────────
with open("scratch/generate_report_p1.py", "r", encoding="utf-8") as f:
    p1 = f.read()

results = {}

# A1: Fix duplicated "investment"
old = "and extensive time investment\u2014representing a significant and recurring investment of faculty effort."
new = "and extensive time investment, representing a significant and recurring commitment of faculty effort."
if old in p1:
    p1 = p1.replace(old, new)
    results["A1"] = "OK"
else:
    results["A1"] = "FAIL (not found)"

# A2: Remove "empirical validation of"
old = "empirical validation of "
if old in p1:
    p1 = p1.replace(old, "")
    results["A2"] = "OK"
else:
    results["A2"] = "FAIL (not found)"

# A3: Fix Objective 7 wording
old = "To establish an automated test suite guaranteeing 100% offline verification across blueprint balancing"
new = "To establish an automated test suite that runs fully offline, covering blueprint balancing"
if old in p1:
    p1 = p1.replace(old, new)
    results["A3"] = "OK"
else:
    results["A3"] = "FAIL (not found)"

# A4a: Add [2] after "in 1956"
old = "Benjamin Bloom introduced the Taxonomy of Educational Objectives in 1956."
new = "Benjamin Bloom introduced the Taxonomy of Educational Objectives in 1956 [2]."
if old in p1:
    p1 = p1.replace(old, new)
    results["A4a"] = "OK"
else:
    results["A4a"] = "FAIL (not found)"

# A4b: Add [3] after "Anderson and Krathwohl" → "Anderson and Krathwohl [3] published"
old = "Lorin Anderson and David Krathwohl published"
new = "Lorin Anderson and David Krathwohl [3] published"
if old in p1:
    p1 = p1.replace(old, new)
    results["A4b"] = "OK"
else:
    results["A4b"] = "FAIL (not found)"

# A4c: Check Lewis et al. [1] is present
if "Lewis et al. [1] introduced Retrieval-Augmented Generation" in p1:
    results["A4c"] = "OK (already present)"
else:
    results["A4c"] = "FAIL (not found)"

# A5a: "catastrophic data privacy"
old = "introduces catastrophic data privacy and leakage risks"
new = "introduces serious data privacy and leakage risks"
if old in p1:
    p1 = p1.replace(old, new)
    results["A5a"] = "OK"
else:
    results["A5a"] = "FAIL (not found)"

# A5b: "severe insurmountable barriers"
old = "faces severe insurmountable barriers"
new = "faces significant barriers"
if old in p1:
    p1 = p1.replace(old, new)
    results["A5b"] = "OK"
else:
    results["A5b"] = "FAIL (not found)"

# A6: Table 2.1 Data Privacy row
old = "Guaranteed Privacy (100% offline, air-gapped)"
new = "Local by default (no external calls with the default Ollama provider; optional cloud providers disabled)"
if old in p1:
    p1 = p1.replace(old, new)
    results["A6"] = "OK"
else:
    results["A6"] = "FAIL (not found)"

# A7: Add citations to tech stack sentence
old = "The technical stack chosen for the project consists entirely of enterprise-grade, permissive open-source libraries and frameworks, summarized in Table 2.2."
new = "The technical stack chosen for the project consists entirely of enterprise-grade, permissive open-source libraries and frameworks [5, 6, 7, 12, 13, 14], summarized in Table 2.2."
if old in p1:
    p1 = p1.replace(old, new)
    results["A7"] = "OK"
else:
    results["A7"] = "FAIL (not found)"

with open("scratch/generate_report_p1.py", "w", encoding="utf-8") as f:
    f.write(p1)

# ─────────────────── P2 ───────────────────
with open("scratch/generate_report_p2.py", "r", encoding="utf-8") as f:
    p2 = f.read()

# B1: "18 specialized test modules" → "32 test modules"
old = "259 tests organized across 18 specialized test modules"
new = "259 tests organized across 32 test modules"
if old in p2:
    p2 = p2.replace(old, new)
    results["B1"] = "OK"
else:
    results["B1"] = "FAIL (not found)"

# B2: Skipped (no "18" in total row)
results["B2"] = "SKIP (no '18' in total row as briefed)"

# B3: "completely eliminates recurring cloud API expenses"
old = "completely eliminates recurring cloud API expenses"
new = "avoids recurring cloud API expenses"
if old in p2:
    p2 = p2.replace(old, new)
    results["B3"] = "OK"
else:
    results["B3"] = "FAIL (not found)"

# B4: "guarantees strict adherence to Bloom" → "enforces Bloom"
old = "guarantees strict adherence to Bloom's Taxonomy cognitive bands and Course Outcome weightages"
new = "enforces Bloom's Taxonomy cognitive band targets and Course Outcome weightages"
if old in p2:
    p2 = p2.replace(old, new)
    results["B4"] = "OK"
else:
    results["B4"] = "FAIL (not found)"

# B5: Add [3] for Anderson and Krathwohl
old = "The system incorporates Anderson and Krathwohl"
new = "The system incorporates Anderson and Krathwohl [3]"
if old in p2:
    p2 = p2.replace(old, new)
    results["B5"] = "OK"
else:
    results["B5"] = "FAIL (not found)"

# B6a: Rename Figure 5.2 caption
old = 'add_image_figure(doc, fig_52_path, "5.2", "End-to-End Generation and Validation Sequence Diagram"'
new = 'add_image_figure(doc, fig_52_path, "5.2", "End-to-End Generation and Validation Workflow"'
if old in p2:
    p2 = p2.replace(old, new)
    results["B6a"] = "OK"
else:
    results["B6a"] = "FAIL (not found)"

# B6b: Rename heading 5.2.1
old = 'add_h3(doc, "5.2.1 Sequence Diagram")'
new = 'add_h3(doc, "5.2.1 End-to-End Generation and Validation Workflow")'
if old in p2:
    p2 = p2.replace(old, new)
    results["B6b"] = "OK"
else:
    results["B6b"] = "FAIL (not found)"

# B7: Update total row description to mention 32 modules
old = '"Comprehensive System Verification (Duration: ~22.55s)"'
new = '"Comprehensive System Verification (32 test modules, Duration: ~22.55s)"'
if old in p2:
    p2 = p2.replace(old, new)
    results["B7"] = "OK"
else:
    results["B7"] = "FAIL (not found)"

with open("scratch/generate_report_p2.py", "w", encoding="utf-8") as f:
    f.write(p2)

for k, v in sorted(results.items()):
    print(f"  {k}: {v}")
