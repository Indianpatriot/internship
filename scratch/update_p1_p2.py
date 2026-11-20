import re

# ==========================================
# 1. Update generate_report_p1.py
# ==========================================
with open("scratch/generate_report_p1.py", "r", encoding="utf-8") as f:
    p1 = f.read()

# 1.1 Project Description fixes
p1 = p1.replace(
    "and extensive time investment—representing a significant and recurring investment of faculty effort.",
    "and extensive time investment, representing a significant and recurring commitment of faculty effort."
)
p1 = p1.replace(
    "and extensive time investment—representing a significant and recurring commitment of faculty effort.",
    "and extensive time investment, representing a significant and recurring commitment of faculty effort."
)
p1 = p1.replace(
    "introduces catastrophic data privacy and leakage risks",
    "introduces serious data privacy and leakage risks"
)
p1 = p1.replace(
    "faces severe insurmountable barriers",
    "faces significant operational and privacy barriers"
)
p1 = p1.replace(
    "presents the design, implementation, and empirical validation of an air-gapped",
    "presents the design, implementation, and evaluation of an air-gapped"
)

# 1.2 Background citations and renumbering
# Order of appearance: Bloom 1956 [1], Anderson & Krathwohl 2001 [2], Lewis et al. 2020 [3]
p1 = p1.replace(
    "since Benjamin Bloom introduced the Taxonomy of Educational Objectives in 1956.",
    "since Benjamin Bloom introduced the Taxonomy of Educational Objectives in 1956 [1]."
)
p1 = p1.replace(
    "In 2001, Lorin Anderson and David Krathwohl published a comprehensive revision",
    "In 2001, Lorin Anderson and David Krathwohl [2] published a comprehensive revision"
)
p1 = p1.replace(
    "The emergence of Retrieval-Augmented Generation (RAG) by Lewis et al. in 2020",
    "The emergence of Retrieval-Augmented Generation (RAG) by Lewis et al. [3] in 2020"
)
p1 = p1.replace(
    "Lewis et al. [1]",
    "Lewis et al. [3]"
)

# Objective 7 wording
p1 = p1.replace(
    "To establish an automated test suite guaranteeing 100% offline verification across blueprint balancing",
    "To establish an automated test suite that runs offline, verifying blueprint balancing"
)

# Chapter 2 body headings
p1 = p1.replace('add_h2(doc, "Literature Survey")', 'add_h2(doc, "2.1 Literature Survey")')
p1 = p1.replace('add_h2(doc, "Existing and Proposed System")', 'add_h2(doc, "2.2 Existing and Proposed System")')
p1 = p1.replace('add_h2(doc, "Tools and Technologies used")', 'add_h2(doc, "2.3 Tools and Technologies used")')
p1 = p1.replace('add_h2(doc, "Hardware and Software Requirements")', 'add_h2(doc, "2.4 Hardware and Software Requirements")')

# Literature Survey text & citations
# Mitkov [4], Vaswani [5], Lewis [3], Reimers [6], Xiao [7], Meta Llama 3 [8], Ollama [9], Bloom & Anderson [1, 2]
p1 = p1.replace("Mitkov et al. [15]", "Mitkov et al. [4]")
p1 = p1.replace("pretrained models [6]", "pretrained models [5]")
p1 = p1.replace("Xiao et al. [4]", "Xiao et al. [7]")
p1 = p1.replace("Reimers and Gurevych [5]", "Reimers and Gurevych [6]")
p1 = p1.replace("Llama 3 and Llama 3.1 [7]", "Llama 3 and Llama 3.1 [8]")
p1 = p1.replace("The Ollama project [12]", "The Ollama project [9]")

# Remove the AICTE sentence/citation
old_aicte_para_fragment = "Simultaneously, accreditation and educational frameworks [3, 10] formalized the requirement that university examinations must align with revised Bloom's Taxonomy levels [3], establishing clear cognitive thresholds across engineering curricula."
new_framework_para_fragment = "Simultaneously, educational assessment frameworks formalized the requirement that university examinations must align with revised Bloom's Taxonomy levels [1, 2], establishing clear cognitive thresholds across engineering curricula."
p1 = p1.replace(old_aicte_para_fragment, new_framework_para_fragment)

# Also check for curly apostrophe variant
old_aicte_para_fragment2 = "Simultaneously, accreditation and educational frameworks [3, 10] formalized the requirement that university examinations must align with revised Bloom’s Taxonomy levels [3], establishing clear cognitive thresholds across engineering curricula."
p1 = p1.replace(old_aicte_para_fragment2, new_framework_para_fragment)

# Table 2.1 Proposed System Data Privacy
p1 = p1.replace(
    '["Data Privacy", "Complete privacy (Confidential inside dept.)", "Severe risk (Data sent to commercial servers)", "Complete privacy (Local machine execution)", "Guaranteed Privacy (100% offline, air-gapped)"]',
    '["Data Privacy", "Complete privacy (Confidential inside dept.)", "Severe risk (Data sent to commercial servers)", "Complete privacy (Local machine execution)", "Local by default (no external calls with the default Ollama provider)"]'
)

# 2.3 Tools and Technologies used text - cite PyMuPDF [10] and ReportLab [11]
p1 = p1.replace(
    'The technical stack chosen for the project consists entirely of enterprise-grade, permissive open-source libraries and frameworks, summarized in Table 2.2.',
    'The technical stack chosen for the project consists entirely of enterprise-grade, permissive open-source libraries and frameworks [6, 7, 8, 9, 10, 11], summarized in Table 2.2.'
)

# Chapter 3 headings
p1 = p1.replace('add_h2(doc, "Introduction")', 'add_h2(doc, "3.1 Introduction")')
p1 = p1.replace('add_h2(doc, "General Description")', 'add_h2(doc, "3.2 General Description")')
p1 = p1.replace('add_h2(doc, "Functional Requirement")', 'add_h2(doc, "3.3 Functional Requirement")')
p1 = p1.replace('add_h2(doc, "External Interfaces Requirements")', 'add_h2(doc, "3.4 External Interfaces Requirements")')
p1 = p1.replace('add_h2(doc, "Non Functional Requirements")', 'add_h2(doc, "3.5 Non Functional Requirements")')
p1 = p1.replace('add_h2(doc, "Design Constraints")', 'add_h2(doc, "3.6 Design Constraints")')
p1 = p1.replace('add_h2(doc, "Other Requirements (If applicable)")', 'add_h2(doc, "3.7 Other Requirements (If applicable)")')

# Chapter 4 headings
p1 = p1.replace('add_h2(doc, "System Perspective /Architectural Design")', 'add_h2(doc, "4.1 System Perspective / Architectural Design")')
p1 = p1.replace('add_h2(doc, "Context Diagram")', 'add_h2(doc, "4.2 Context Diagram")')

# Cite PyMuPDF [10] and ReportLab [11] in 4.1 text
p1 = p1.replace(
    'using python-docx (Word) and ReportLab (PDF)',
    'using PyMuPDF [10] for ingestion, python-docx for Word, and ReportLab [11] for PDF'
)

with open("scratch/generate_report_p1.py", "w", encoding="utf-8") as f:
    f.write(p1)
print("Updated generate_report_p1.py successfully.")


# ==========================================
# 2. Update generate_report_p2.py
# ==========================================
with open("scratch/generate_report_p2.py", "r", encoding="utf-8") as f:
    p2 = f.read()

# Chapter 5 headings
p2 = p2.replace('add_h2(doc, "System Design")', 'add_h2(doc, "5.1 System Design")')
p2 = p2.replace('add_h2(doc, "Detailed design")', 'add_h2(doc, "5.2 Detailed design")')

# Rename Figure 5.2 and Heading 5.2.1
p2 = p2.replace(
    'add_h3(doc, "5.2.1 Sequence Diagram")',
    'add_h3(doc, "5.2.1 End-to-End Generation and Validation Workflow")'
)
p2 = p2.replace(
    'add_image_figure(doc, fig_52_path, "5.2", "End-to-End Generation and Validation Sequence Diagram", width_inches=6.3)',
    'add_image_figure(doc, fig_52_path, "5.2", "End-to-End Generation and Validation Workflow", width_inches=6.1)'
)

# In 5.2.4: add citation [2] for Anderson and Krathwohl
p2 = p2.replace(
    "The system incorporates Anderson and Krathwohl's (2001) Revised Bloom's Taxonomy",
    "The system incorporates Anderson and Krathwohl's [2] Revised Bloom's Taxonomy"
)
p2 = p2.replace(
    "The system incorporates Anderson and Krathwohl’s (2001) Revised Bloom’s Taxonomy",
    "The system incorporates Anderson and Krathwohl's [2] Revised Bloom's Taxonomy"
)

# Chapter 6 headings
p2 = p2.replace('add_h2(doc, "Code Snippets / PDL")', 'add_h2(doc, "6.1 Code Snippets / PDL")')
p2 = p2.replace('add_h2(doc, "Implementation")', 'add_h2(doc, "6.2 Implementation")')

# Chapter 7 headings & claims
p2 = p2.replace('add_h2(doc, "Test cases")', 'add_h2(doc, "7.1 Test cases")')
p2 = p2.replace('add_h2(doc, "Testing and Validations")', 'add_h2(doc, "7.2 Testing and Validations")')

# 32 test modules instead of 18
p2 = p2.replace("across 18 specialized test modules", "across 32 test modules")

# Table 7.2 summary row
p2 = p2.replace(
    '["Total Passing Test Suite", "Comprehensive System Verification (Duration: ~22.55s)", "259", "100% PASS"]',
    '["Total Passing Test Suite", "Comprehensive System Verification (32 test modules, Duration: ~22.55s)", "259", "100% PASS"]'
)

# Chapter 8 Conclusion softened claims
p2 = p2.replace(
    "completely eliminates recurring cloud API expenses",
    "avoids recurring cloud API expenses"
)
p2 = p2.replace(
    "guarantees strict adherence to Bloom’s Taxonomy cognitive bands and Course Outcome weightages",
    "enforces target Bloom's Taxonomy cognitive bands and Course Outcome weightages"
)
p2 = p2.replace(
    "guarantees strict adherence to Bloom's Taxonomy cognitive bands and Course Outcome weightages",
    "enforces target Bloom's Taxonomy cognitive bands and Course Outcome weightages"
)

# Bibliography renumbered and cleaned
new_bib = '''def build_bibliography(doc):
    doc.add_page_break()
    add_h1(doc, "Bibliography")
    
    references = [
        "[1] B. S. Bloom, M. D. Engelhart, E. J. Furst, W. H. Hill, and D. R. Krathwohl, Taxonomy of Educational Objectives: The Classification of Educational Goals. Handbook I: Cognitive Domain, New York: David McKay Company, 1956.",
        "[2] L. W. Anderson and D. R. Krathwohl (Eds.), A Taxonomy for Learning, Teaching, and Assessing: A Revision of Bloom's Taxonomy of Educational Objectives, New York: Longman, 2001.",
        "[3] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, \\"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[4] R. Mitkov, L. A. Ha, and N. Karamanis, \\"A Computer-Aided Environment for Generating Multiple-Choice Tests,\\" Natural Language Engineering, vol. 12, no. 2, pp. 177–194, 2006.",
        "[5] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, \\"Attention Is All You Need,\\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998–6008, 2017.",
        "[6] N. Reimers and I. Gurevych, \\"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\\" in Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992, 2019.",
        "[7] S. Xiao, Z. Liu, P. Zhang, and N. Muennighoff, \\"C-Pack: Packaged Resources to Advance General Chinese and English Embedding,\\" arXiv preprint arXiv:2309.07597, 2023.",
        "[8] Meta AI, \\"The Llama 3 Herd of Models,\\" arXiv preprint arXiv:2407.21783, 2024.",
        "[9] Ollama Authors, \\"Ollama: Get up and running with large language models locally,\\" GitHub Repository, https://github.com/ollama/ollama, 2024.",
        "[10] J. McKie et al., \\"PyMuPDF: High-performance Python bindings for MuPDF,\\" Artifex Software, https://github.com/pymupdf/PyMuPDF, 2024.",
        "[11] ReportLab Authors, \\"ReportLab PDF Generation User Guide,\\" ReportLab Europe Ltd., https://www.reportlab.com/docs/reportlab-userguide.pdf, 2024."
    ]
    
    for ref in references:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)'''

# Replace build_bibliography function
p2 = re.sub(r'def build_bibliography\(doc\):.*?(?=(?:\n\nprint|$))', new_bib, p2, flags=re.DOTALL)

with open("scratch/generate_report_p2.py", "w", encoding="utf-8") as f:
    f.write(p2)
print("Updated generate_report_p2.py successfully.")
