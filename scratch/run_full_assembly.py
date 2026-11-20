"""Complete two-pass assembly script with real PDF page number synchronization."""
import os
import sys
sys.path.insert(0, ".")
import copy
import fitz  # PyMuPDF
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn

from scratch.generate_report_p1 import build_chapter_1, build_chapter_2, build_chapter_3, build_chapter_4
from scratch.generate_report_p2 import build_chapter_5, build_chapter_6, build_chapter_7, build_chapter_8, build_chapter_9_appendix, build_bibliography
from scratch.report_primitives import set_cell_margins, set_cell_shading, set_table_borders

INPUT_DOCX = "MCA462N_Internship_Report_Coverpages.docx"
FINAL_DOCX = "MCA462N_Internship_Report_Final.docx"
FINAL_PDF = "MCA462N_Internship_Report_Final.pdf"

FIGURES_META = [
    ("Figure 4.1", "4.1", "High-Level System Architecture of Local RAG Question Paper Generator"),
    ("Figure 4.2", "4.2", "Context Diagram (DFD Level 0) of the Exam Generation Platform"),
    ("Figure 5.1", "5.1", "Level 1 Data Flow Diagram (DFD) of Ingestion, Retrieval, Generation, and Export"),
    ("Figure 5.2", "5.2", "End-to-End Generation and Validation Workflow"),
    ("Figure 5.3", "5.3", "Module Interaction and Package Architecture Diagram"),
    ("Figure 5.4a", "5.4a", "Core Data Models - Blueprint and Planning Entities"),
    ("Figure 5.4b", "5.4b", "Core Data Models - Question, Rubric and Multimodal Asset Entities"),
    ("Figure 6.1", "6.1", "Streamlit Web UI - Textbook Ingestion and Syllabus Upload Interface [Screenshot]"),
    ("Figure 6.2", "6.2", "Streamlit Web UI - Unit-to-Source Mapping and Topic Alignment Interface [Screenshot]"),
    ("Figure 6.3", "6.3", "Streamlit Web UI - Blueprint Configuration, Bloom's Bands, and Course Outcome Weights [Screenshot]"),
    ("Figure 6.4", "6.4", "Streamlit Web UI - Generated Question Paper, Verified Model Answers, and Itemized Marking Scheme Review [Screenshot]"),
    ("Figure 6.5", "6.5", "Local Ollama Server Execution Terminal Showing Llama 3.1 8B Model Serving and Concurrency Clamping [Screenshot]"),
    ("Figure 6.6", "6.6", "Exported Faculty Question Paper Document in Microsoft Word (.docx) and Adobe PDF Formats [Screenshot]"),
]

TABLES_META = [
    ("Table 2.1", "2.1", "Comparison of Existing Question Paper Generation Systems vs. Proposed System"),
    ("Table 2.2", "2.2", "Tools and Technologies Used in the Implementation"),
    ("Table 2.3", "2.3", "Minimum and Recommended Hardware Requirements"),
    ("Table 2.4", "2.4", "Software Environment and Dependency Specifications"),
    ("Table 3.1", "3.1", "Functional Requirements Specification"),
    ("Table 3.2", "3.2", "Non-Functional Requirements Specification"),
    ("Table 3.3", "3.3", "Bloom's Taxonomy Cognitive Levels and Action Verb Distribution"),
    ("Table 5.1", "5.1", "Revised Bloom's Two-Dimensional Taxonomy Matrix Structure"),
    ("Table 5.2", "5.2", "Core Data Contract Fields and Schemas"),
    ("Table 6.1", "6.1", "Key Configuration Parameters and Environment Variables"),
    ("Table 7.1", "7.1", "Comprehensive Software Test Cases and Execution Results"),
    ("Table 7.2", "7.2", "Pytest Automated Test Suite Summary Across Functional Modules"),
]

# (template_match_prefix, label_to_write_in_toc, body_search_key)
# Note: For List Paragraph entries, the style already applies automatic numbering (e.g. 2.1), so label is the base name.
TOC_ITEMS = [
    ("Chapter 1: Introduction", "Chapter 1: Introduction", "Chapter 1: Introduction"),
    ("1.1 Project Description", "1.1 Project Description", "1.1 Project Description"),
    ("Chapter 2: Literature Review", "Chapter 2: Literature Review", "Chapter 2: Literature Review"),
    ("Literature Survey", "Literature Survey", "2.1 Literature Survey"),
    ("Existing and Proposed System", "Existing and Proposed System", "2.2 Existing and Proposed System"),
    ("Tools and Technologies used", "Tools and Technologies used", "2.3 Tools and Technologies used"),
    ("Hardware and Software Requirements", "Hardware and Software Requirements", "2.4 Hardware and Software Requirements"),
    ("Chapter 3: Software Requirement Specifications", "Chapter 3: Software Requirement Specifications", "Chapter 3: Software Requirement Specifications"),
    ("Introduction", "Introduction", "3.1 Introduction"),
    ("General Description", "General Description", "3.2 General Description"),
    ("Functional Requirement", "Functional Requirement", "3.3 Functional Requirement"),
    ("External Interfaces Requirements", "External Interfaces Requirements", "3.4 External Interfaces Requirements"),
    ("Non Functional Requirements", "Non Functional Requirements", "3.5 Non Functional Requirements"),
    ("Design Constraints", "Design Constraints", "3.6 Design Constraints"),
    ("Other Requirements (If applicable)", "Other Requirements (If applicable)", "3.7 Other Requirements (If applicable)"),
    ("Chapter 4: System Design", "Chapter 4: System Design", "Chapter 4: System Design"),
    ("System Perspective /Architectural Design", "System Perspective /Architectural Design", "4.1 System Perspective"),
    ("Context Diagram", "Context Diagram", "4.2 Context Diagram"),
    ("Chapter 5: Detailed Design", "Chapter 5: Detailed Design", "Chapter 5: Detailed Design"),
    ("System Design", "System Design", "5.1 System Design"),
    ("Detailed design", "Detailed design", "5.2 Detailed design"),
    ("Chapter 6 Implementation", "Chapter 6 Implementation", "Chapter 6 Implementation"),
    ("Code Snippets / PDL", "Code Snippets / PDL", "6.1 Code Snippets / PDL"),
    ("Implementation", "Implementation", "6.2 Implementation"),
    ("Chapter 7: Software Testing", "Chapter 7: Software Testing", "Chapter 7: Software Testing"),
    ("Test cases", "Test cases", "7.1 Test cases"),
    ("Testing and Validations", "Testing and Validations", "7.2 Testing and Validations"),
    ("Chapter 8: Conclusion", "Chapter 8: Conclusion", "Chapter 8: Conclusion"),
    ("Chapter 9: Future Enhancements", "Chapter 9: Future Enhancements", "Chapter 9: Future Enhancements"),
    ("Bibliography", "Bibliography", "Bibliography"),
]

# Chronological order of headings for scanning
ALL_HEADINGS_CHRONOLOGICAL = [
    ("Chapter 1: Introduction", "Chapter 1: Introduction"),
    ("1.1 Project Description", "1.1 Project Description"),
    ("1.2 Background", "1.2 Background"),
    ("1.3 Problem Statement", "1.3 Problem Statement"),
    ("1.4 Objectives", "1.4 Objectives"),
    ("1.5 Scope", "1.5 Scope"),
    ("Chapter 2: Literature Review", "Chapter 2: Literature Review"),
    ("Literature Survey", "2.1 Literature Survey"),
    ("Existing and Proposed System", "2.2 Existing and Proposed System"),
    ("Tools and Technologies used", "2.3 Tools and Technologies used"),
    ("Hardware and Software Requirements", "2.4 Hardware and Software Requirements"),
    ("Chapter 3: Software Requirement Specifications", "Chapter 3: Software Requirement Specifications"),
    ("Introduction", "3.1 Introduction"),
    ("General Description", "3.2 General Description"),
    ("Functional Requirement", "3.3 Functional Requirement"),
    ("External Interfaces Requirements", "3.4 External Interfaces Requirements"),
    ("Non Functional Requirements", "3.5 Non Functional Requirements"),
    ("Design Constraints", "3.6 Design Constraints"),
    ("Other Requirements (If applicable)", "3.7 Other Requirements (If applicable)"),
    ("Chapter 4: System Design", "Chapter 4: System Design"),
    ("System Perspective /Architectural Design", "4.1 System Perspective"),
    ("Context Diagram", "4.2 Context Diagram"),
    ("Chapter 5: Detailed Design", "Chapter 5: Detailed Design"),
    ("System Design", "5.1 System Design"),
    ("Detailed design", "5.2 Detailed design"),
    ("Chapter 6 Implementation", "Chapter 6 Implementation"),
    ("Code Snippets / PDL", "6.1 Code Snippets / PDL"),
    ("Implementation", "6.2 Implementation"),
    ("6.3 System Screenshots & Interface Placeholders", "6.3 System Screenshots"),
    ("Chapter 7: Software Testing", "Chapter 7: Software Testing"),
    ("Test cases", "7.1 Test cases"),
    ("Testing and Validations", "7.2 Testing and Validations"),
    ("Chapter 8: Conclusion", "Chapter 8: Conclusion"),
    ("Chapter 9: Future Enhancements", "Chapter 9: Future Enhancements"),
    ("Appendix", "Appendix"),
    ("Bibliography", "Bibliography"),
]


def make_entry_from_1_1(p_1_1_elem, label, pg_num, is_bold=False):
    """Copy the paragraph XML of the working 1.1 entry exactly, updating label and page number."""
    new_p = copy.deepcopy(p_1_1_elem)
    runs = new_p.findall(qn("w:r"))
    r_label = runs[1]
    r_pg = runs[2]
    r_label.find(qn("w:t")).text = label
    r_pg.find(qn("w:t")).text = str(pg_num)
    if is_bold:
        r_label.find(qn("w:rPr")).append(parse_xml(r'<w:b xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
        r_pg.find(qn("w:rPr")).append(parse_xml(r'<w:b xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))
    return new_p


def build_docx(toc_pages=None, lof_pages=None, lot_pages=None):
    doc = docx.Document(INPUT_DOCX)
    
    # 1. Reset huge spacing before (v) and (vi)
    for p in doc.paragraphs:
        if p.text.strip() in ["(v)", "(vi)"]:
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(2)
            
    # 2. Clean up empty paragraphs in front matter WITHOUT removing sectPr
    for p in list(doc.paragraphs):
        if not p.text.strip() and not p._p.xpath("./w:pPr/w:sectPr"):
            p._element.getparent().remove(p._element)

    # 3. Update Table of Contents (P190 to P219)
    if toc_pages:
        p_1_1_elem = None
        para_by_label = {}
        updated_labels = set()

        for p in doc.paragraphs:
            txt = p.text.strip()
            for tmpl_prefix, label, body_key in TOC_ITEMS:
                if txt.startswith(tmpl_prefix) and label not in updated_labels:
                    pg_num = toc_pages.get(label, 1)
                    pPr = p._p.get_or_add_pPr()
                    tabs = parse_xml(
                        r"""<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
                            <w:tab w:val="right" w:leader="dot" w:pos="9600"/>
                        </w:tabs>"""
                    )
                    pPr.append(tabs)
                    p.text = ""
                    is_bold = "Chapter" in label or label in ["Bibliography", "Appendix"]
                    r1 = p.add_run(label)
                    r1.font.name = "Times New Roman"
                    r1.font.size = Pt(10)
                    r1.bold = is_bold
                    r2 = p.add_run(f"\t{pg_num}")
                    r2.font.name = "Times New Roman"
                    r2.font.size = Pt(10)
                    r2.bold = is_bold

                    updated_labels.add(label)
                    para_by_label[label] = p
                    if label == "1.1 Project Description":
                        p_1_1_elem = copy.deepcopy(p._p)
                    break

        # Insert 1.2 to 1.5 by copying 1.1 XML exactly
        if p_1_1_elem is not None and "1.1 Project Description" in para_by_label:
            ref_elem = para_by_label["1.1 Project Description"]._p
            for sub_lbl in reversed(["1.2 Background", "1.3 Problem Statement", "1.4 Objectives", "1.5 Scope"]):
                sub_pg = toc_pages.get(sub_lbl, 2)
                cloned = make_entry_from_1_1(p_1_1_elem, sub_lbl, sub_pg, is_bold=False)
                ref_elem.addnext(cloned)

        # Insert 6.3 System Screenshots after 6.2 Implementation by copying 1.1 XML
        if p_1_1_elem is not None and "Implementation" in para_by_label:
            ref_elem = para_by_label["Implementation"]._p
            ss_lbl = "6.3 System Screenshots & Interface Placeholders"
            ss_pg = toc_pages.get(ss_lbl, 22)
            cloned = make_entry_from_1_1(p_1_1_elem, ss_lbl, ss_pg, is_bold=False)
            ref_elem.addnext(cloned)

        # Insert Appendix after Chapter 9 by copying 1.1 XML with bold
        if p_1_1_elem is not None and "Chapter 9: Future Enhancements" in para_by_label:
            ref_elem = para_by_label["Chapter 9: Future Enhancements"]._p
            app_lbl = "Appendix"
            app_pg = toc_pages.get(app_lbl, 30)
            cloned = make_entry_from_1_1(p_1_1_elem, app_lbl, app_pg, is_bold=True)
            ref_elem.addnext(cloned)

    # 4. Update List of Figures (Table 3)
    t_lof = doc.tables[3]
    while len(t_lof.rows) > 1:
        t_lof._tbl.remove(t_lof.rows[-1]._tr)
        
    for fig_no, num, fig_name in FIGURES_META:
        pg = lof_pages.get(fig_no, 1) if lof_pages else 1
        row = t_lof.add_row()
        cells = row.cells
        cells[0].text = fig_no
        cells[1].text = fig_name
        cells[2].text = str(pg)
        for c_idx, cell in enumerate(cells):
            set_cell_margins(cell, top=25, bottom=25, left=60, right=60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if p.runs:
                p.runs[0].font.name = "Times New Roman"
                p.runs[0].font.size = Pt(8.5)
        cells[0].width = Inches(1.1)
        cells[1].width = Inches(4.5)
        cells[2].width = Inches(0.9)
    set_table_borders(t_lof, color="CBD5E0", sz="4", val="single")

    # 5. Update List of Tables (Table 4)
    t_lot = doc.tables[4]
    while len(t_lot.rows) > 1:
        t_lot._tbl.remove(t_lot.rows[-1]._tr)
        
    for tbl_no, num, tbl_name in TABLES_META:
        pg = lot_pages.get(tbl_no, 1) if lot_pages else 1
        row = t_lot.add_row()
        cells = row.cells
        cells[0].text = tbl_no
        cells[1].text = tbl_name
        cells[2].text = str(pg)
        for c_idx, cell in enumerate(cells):
            set_cell_margins(cell, top=25, bottom=25, left=60, right=60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if p.runs:
                p.runs[0].font.name = "Times New Roman"
                p.runs[0].font.size = Pt(8.5)
        cells[0].width = Inches(1.1)
        cells[1].width = Inches(4.5)
        cells[2].width = Inches(0.9)
    set_table_borders(t_lot, color="CBD5E0", sz="4", val="single")

    # 6. Add Body Section (Section 9) with page restart at 1
    body_sec = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    body_sec.header.is_linked_to_previous = False
    body_sec.footer.is_linked_to_previous = False
    
    sectPr = body_sec._sectPr
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), "1")
    sectPr.append(pgNumType)
    
    # Add page number field in footer
    footer_p = body_sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer_p.add_run()
    footer_run.font.name = "Times New Roman"
    footer_run.font.size = Pt(10)
    
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    
    footer_run._r.append(fldChar1)
    footer_run._r.append(instrText)
    footer_run._r.append(fldChar2)
    footer_run._r.append(fldChar3)

    # 7. Build All Chapters
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_chapter_4(doc)
    build_chapter_5(doc)
    build_chapter_6(doc)
    build_chapter_7(doc)
    build_chapter_8(doc)
    build_chapter_9_appendix(doc)
    build_bibliography(doc)

    doc.save(FINAL_DOCX)
    print("Saved", FINAL_DOCX)


def scan_pdf_pages():
    doc = fitz.open(FINAL_PDF)
    print(f"Scanning {FINAL_PDF}: Total pages = {len(doc)}")
    
    # Find PDF page where body page 1 starts
    body_start_pdf_page = None
    for p_idx in range(7, len(doc)):
        text = doc[p_idx].get_text()
        if "Chapter 1: Introduction" in text and "Table of Contents" not in text and "Chapter 2:" not in text:
            body_start_pdf_page = p_idx + 1
            break
            
    if not body_start_pdf_page:
        raise RuntimeError("Could not find start of Chapter 1 in PDF!")
            
    print(f"Body starts at PDF page {body_start_pdf_page}")
    offset = body_start_pdf_page - 1

    def to_body(pdf_p):
        return max(1, pdf_p - offset)

    # 1. Scan TOC Headings in strict chronological order
    toc_pages = {}
    current_search_idx = offset

    for label, search_key in ALL_HEADINGS_CHRONOLOGICAL:
        found_pg = None
        for p_idx in range(current_search_idx, len(doc)):
            text = doc[p_idx].get_text()
            lines = [l.strip().lower() for l in text.split("\n")]
            if any(l.startswith(search_key.lower()) or l == search_key.lower() or search_key.lower() in l for l in lines):
                found_pg = to_body(p_idx + 1)
                current_search_idx = p_idx
                break
        if not found_pg:
            print(f"WARNING: Could not find TOC key '{search_key}' in PDF, fallback to {to_body(current_search_idx + 1)}")
            found_pg = to_body(current_search_idx + 1)
        toc_pages[label] = found_pg

    # 2. Scan Figure CAPTION pages (strictly look for 'figure X.Y:')
    lof_pages = {}
    for fig_no, num, fig_name in FIGURES_META:
        found_pg = None
        target = f"figure {num}:"
        for p_idx in range(offset, len(doc)):
            text = doc[p_idx].get_text().lower()
            if target in text:
                found_pg = to_body(p_idx + 1)
                break
        if not found_pg:
            print(f"WARNING: Could not find figure caption '{target}' in PDF")
        lof_pages[fig_no] = found_pg or 1

    # 3. Scan Table CAPTION pages (strictly look for 'table X.Y:')
    lot_pages = {}
    for tbl_no, num, tbl_name in TABLES_META:
        found_pg = None
        target = f"table {num}:"
        for p_idx in range(offset, len(doc)):
            text = doc[p_idx].get_text().lower()
            if target in text:
                found_pg = to_body(p_idx + 1)
                break
        if not found_pg:
            print(f"WARNING: Could not find table caption '{target}' in PDF")
        lot_pages[tbl_no] = found_pg or 1

    return toc_pages, lof_pages, lot_pages


if __name__ == "__main__":
    print("=== PASS 1: Initial Build ===")
    build_docx()
    os.system(f"libreoffice --headless --convert-to pdf {FINAL_DOCX}")
    
    print("\n=== SCANNING PDF PAGE NUMBERS (CAPTION ACCURATE) ===")
    toc_p, lof_p, lot_p = scan_pdf_pages()
    print("TOC Pages:", toc_p)
    print("LOF Pages:", lof_p)
    print("LOT Pages:", lot_p)
    
    print("\n=== PASS 2: Synchronized Build ===")
    build_docx(toc_pages=toc_p, lof_pages=lof_p, lot_pages=lot_p)
    os.system(f"libreoffice --headless --convert-to pdf {FINAL_DOCX}")
    print("=== DONE ===")
