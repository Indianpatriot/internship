"""Complete two-pass assembly script with real PDF page number synchronization."""
import os
import sys
sys.path.insert(0, ".")
import re
import fitz  # PyMuPDF
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from scratch.generate_report_p1 import build_chapter_1, build_chapter_2, build_chapter_3, build_chapter_4
from scratch.generate_report_p2 import build_chapter_5, build_chapter_6, build_chapter_7, build_chapter_8, build_chapter_9_appendix, build_bibliography
from scratch.report_primitives import set_cell_margins, set_cell_shading, set_table_borders

INPUT_DOCX = "MCA462N_Internship_Report_Coverpages.docx"
FINAL_DOCX = "MCA462N_Internship_Report_Final.docx"
FINAL_PDF = "MCA462N_Internship_Report_Final.pdf"

FIGURES_META = [
    ("Figure 4.1", "High-Level System Architecture of Local RAG Question Paper Generator"),
    ("Figure 4.2", "Context Diagram (DFD Level 0) of the Exam Generation Platform"),
    ("Figure 5.1", "Level 1 Data Flow Diagram (DFD) of Ingestion, Retrieval, Generation, and Export"),
    ("Figure 5.2", "End-to-End Generation and Validation Sequence Diagram"),
    ("Figure 5.3", "Module Interaction and Package Architecture Diagram"),
    ("Figure 5.4", "Core Data Models, Schemas & Entity Relationships"),
    ("Figure 6.1", "Streamlit Web UI - Textbook Ingestion and Syllabus Upload Interface [Screenshot]"),
    ("Figure 6.2", "Streamlit Web UI - Unit-to-Source Mapping and Topic Alignment Interface [Screenshot]"),
    ("Figure 6.3", "Streamlit Web UI - Blueprint Configuration, Bloom's Bands, and Course Outcome Weights [Screenshot]"),
    ("Figure 6.4", "Streamlit Web UI - Generated Question Paper, Verified Model Answers, and Itemized Marking Scheme Review [Screenshot]"),
    ("Figure 6.5", "Local Ollama Server Execution Terminal Showing Llama 3.1 8B Model Serving and Concurrency Clamping [Screenshot]"),
    ("Figure 6.6", "Exported Faculty Question Paper Document in Microsoft Word (.docx) and Adobe PDF Formats [Screenshot]"),
]

TABLES_META = [
    ("Table 2.1", "Comparison of Existing Question Paper Generation Systems vs. Proposed System"),
    ("Table 2.2", "Tools and Technologies Used in the Implementation"),
    ("Table 2.3", "Minimum and Recommended Hardware Requirements"),
    ("Table 2.4", "Software Environment and Dependency Specifications"),
    ("Table 3.1", "Functional Requirements Specification"),
    ("Table 3.2", "Non-Functional Requirements Specification"),
    ("Table 3.3", "Bloom's Taxonomy Cognitive Levels and Action Verb Distribution"),
    ("Table 5.1", "Revised Bloom's Two-Dimensional Taxonomy Matrix Structure"),
    ("Table 5.2", "Core Data Contract Fields and Schemas"),
    ("Table 6.1", "Key Configuration Parameters and Environment Variables"),
    ("Table 7.1", "Comprehensive Software Test Cases and Execution Results"),
    ("Table 7.2", "Pytest Automated Test Suite Summary Across Functional Modules"),
]

TOC_KEYS = [
    ("Chapter 1: Introduction", "Chapter 1: Introduction"),
    ("1.1 Project Description", "1.1 Project Description"),
    ("1.2 Background", "1.2 Background"),
    ("1.3 Problem Statement", "1.3 Problem Statement"),
    ("1.4 Objectives", "1.4 Objectives"),
    ("1.5 Scope", "1.5 Scope"),
    ("Chapter 2: Literature Review", "Chapter 2: Literature Review"),
    ("Literature Survey", "Literature Survey"),
    ("Existing and Proposed System", "Existing and Proposed System"),
    ("Tools and Technologies used", "Tools and Technologies used"),
    ("Hardware and Software Requirements", "Hardware and Software Requirements"),
    ("Chapter 3: Software Requirement Specifications", "Chapter 3: Software Requirement Specifications"),
    ("Introduction", "Introduction"),
    ("General Description", "General Description"),
    ("Functional Requirement", "Functional Requirement"),
    ("External Interfaces Requirements", "External Interfaces Requirements"),
    ("Non Functional Requirements", "Non Functional Requirements"),
    ("Design Constraints", "Design Constraints"),
    ("Other Requirements (If applicable)", "Other Requirements (If applicable)"),
    ("Chapter 4: System Design", "Chapter 4: System Design"),
    ("System Perspective /Architectural Design", "System Perspective /Architectural Design"),
    ("Context Diagram", "Context Diagram"),
    ("Chapter 5: Detailed Design", "Chapter 5: Detailed Design"),
    ("System Design", "System Design"),
    ("Detailed design", "Detailed design"),
    ("Chapter 6 Implementation", "Chapter 6 Implementation"),
    ("Code Snippets / PDL", "Code Snippets / PDL"),
    ("Implementation", "Implementation"),
    ("6.3 System Screenshots", "6.3 System Screenshots & Interface Placeholders"),
    ("Chapter 7: Software Testing", "Chapter 7: Software Testing"),
    ("Test cases", "Test cases"),
    ("Testing and Validations", "Testing and Validations"),
    ("Chapter 8: Conclusion", "Chapter 8: Conclusion"),
    ("Chapter 9: Future Enhancements", "Chapter 9: Future Enhancements"),
    ("Appendix", "Appendix"),
    ("Bibliography", "Bibliography"),
]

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

    # 3. Update Table of Contents (P190-P219) + insert new sub-entries
    def _make_toc_para(p_obj, label, pg_num):
        """Rewrite existing paragraph as a dot-leader TOC entry."""
        pPr = p_obj._p.get_or_add_pPr()
        tabs = parse_xml(
            r"""<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
                <w:tab w:val="right" w:leader="dot" w:pos="9600"/>
            </w:tabs>"""
        )
        pPr.append(tabs)
        p_obj.text = ""
        is_bold = "Chapter" in label or label in ("Bibliography", "Appendix")
        r1 = p_obj.add_run(label)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10)
        r1.bold = is_bold
        r2 = p_obj.add_run(f"\t{pg_num}")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(10)
        r2.bold = is_bold

    def _insert_toc_entry_after(ref_p, label, pg_num, style="List Paragraph"):
        """Insert a new TOC paragraph immediately after ref_p._p using python-docx OxmlElement."""
        is_bold = "Chapter" in label or label in ("Bibliography", "Appendix")
        style_id = style.replace(" ", "_")
        # Build paragraph element piece by piece (avoids XML special-char issues)
        p_e = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        pStyle = OxmlElement("w:pStyle")
        pStyle.set(qn("w:val"), style_id)
        pPr.append(pStyle)
        tabs_elem = parse_xml(
            r"""<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
                <w:tab w:val="right" w:leader="dot" w:pos="9600"/>
            </w:tabs>"""
        )
        pPr.append(tabs_elem)
        p_e.append(pPr)
        # Run 1: label text
        r1 = OxmlElement("w:r")
        rPr1 = OxmlElement("w:rPr")
        if is_bold:
            rPr1.append(OxmlElement("w:b"))
        rf1 = OxmlElement("w:rFonts")
        rf1.set(qn("w:ascii"), "Times New Roman")
        rf1.set(qn("w:hAnsi"), "Times New Roman")
        rPr1.append(rf1)
        sz1 = OxmlElement("w:sz"); sz1.set(qn("w:val"), "20"); rPr1.append(sz1)
        r1.append(rPr1)
        t1 = OxmlElement("w:t"); t1.text = label
        r1.append(t1)
        p_e.append(r1)
        # Run 2: tab + page number
        r2 = OxmlElement("w:r")
        rPr2 = OxmlElement("w:rPr")
        if is_bold:
            rPr2.append(OxmlElement("w:b"))
        rf2 = OxmlElement("w:rFonts")
        rf2.set(qn("w:ascii"), "Times New Roman")
        rf2.set(qn("w:hAnsi"), "Times New Roman")
        rPr2.append(rf2)
        sz2 = OxmlElement("w:sz"); sz2.set(qn("w:val"), "20"); rPr2.append(sz2)
        r2.append(rPr2)
        tab_e = OxmlElement("w:tab")
        r2.append(tab_e)
        t2 = OxmlElement("w:t"); t2.text = str(pg_num)
        r2.append(t2)
        p_e.append(r2)
        ref_p._p.addnext(p_e)

    if toc_pages:
        updated = set()
        para_by_label = {}
        for p in doc.paragraphs:
            txt = p.text.strip()
            for key, label in TOC_KEYS:
                if txt.startswith(label) and label not in updated:
                    _make_toc_para(p, label, toc_pages.get(label, 1))
                    updated.add(label)
                    para_by_label[label] = p
                    break

        # Insert extra entries not in template (in reverse order after anchor = correct order)
        if "1.1 Project Description" in para_by_label:
            anchor = para_by_label["1.1 Project Description"]
            for lbl in reversed(["1.2 Background", "1.3 Problem Statement", "1.4 Objectives", "1.5 Scope"]):
                _insert_toc_entry_after(anchor, lbl, toc_pages.get(lbl, 2), style="Body_Text")

        if "Implementation" in para_by_label:
            anchor = para_by_label["Implementation"]
            ss_label = "6.3 System Screenshots & Interface Placeholders"
            ss_pg = toc_pages.get("6.3 System Screenshots & Interface Placeholders",
                                   toc_pages.get("6.3 System Screenshots", 23))
            _insert_toc_entry_after(anchor, ss_label, ss_pg, style="List_Paragraph")

        if "Chapter 9: Future Enhancements" in para_by_label:
            anchor = para_by_label["Chapter 9: Future Enhancements"]
            _insert_toc_entry_after(anchor, "Appendix", toc_pages.get("Appendix", 31), style="Normal")

    # 4. Update List of Figures (Table 3)
    t_lof = doc.tables[3]
    while len(t_lof.rows) > 1:
        t_lof._tbl.remove(t_lof.rows[-1]._tr)
        
    for fig_no, fig_name in FIGURES_META:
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
        
    for tbl_no, tbl_name in TABLES_META:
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
    
    # Find PDF page where body page 1 starts (past the 9 front-matter pages)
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

    toc_pages = {}
    current_search_idx = body_start_pdf_page - 1
    for key, label in TOC_KEYS:
        found_pg = None
        for p_idx in range(current_search_idx, len(doc)):
            text = doc[p_idx].get_text()
            if key.lower() in text.lower():
                found_pg = to_body(p_idx + 1)
                current_search_idx = p_idx
                break
        if not found_pg:
            print(f"WARNING: Could not find TOC key '{key}' in PDF, falling back to current page {to_body(current_search_idx + 1)}")
            found_pg = to_body(current_search_idx + 1)
        toc_pages[label] = found_pg

    lof_pages = {}
    for fig_no, fig_name in FIGURES_META:
        found_pg = None
        for p_idx in range(body_start_pdf_page - 1, len(doc)):
            text = doc[p_idx].get_text()
            if fig_no.lower() in text.lower():
                found_pg = to_body(p_idx + 1)
                break
        if not found_pg:
            print(f"WARNING: Could not find figure '{fig_no}' in PDF")
        lof_pages[fig_no] = found_pg or 1

    lot_pages = {}
    for tbl_no, tbl_name in TABLES_META:
        found_pg = None
        for p_idx in range(body_start_pdf_page - 1, len(doc)):
            text = doc[p_idx].get_text()
            if tbl_no.lower() in text.lower():
                found_pg = to_body(p_idx + 1)
                break
        if not found_pg:
            print(f"WARNING: Could not find table '{tbl_no}' in PDF")
        lot_pages[tbl_no] = found_pg or 1

    return toc_pages, lof_pages, lot_pages

if __name__ == "__main__":
    print("=== PASS 1: Initial Build ===")
    build_docx()
    os.system(f"libreoffice --headless --convert-to pdf {FINAL_DOCX}")
    
    print("\n=== SCANNING PDF PAGE NUMBERS ===")
    toc_p, lof_p, lot_p = scan_pdf_pages()
    print("TOC Pages:", toc_p)
    print("LOF Pages:", lof_p)
    print("LOT Pages:", lot_p)
    
    print("\n=== PASS 2: Synchronized Build ===")
    build_docx(toc_pages=toc_p, lof_pages=lof_p, lot_pages=lot_p)
    os.system(f"libreoffice --headless --convert-to pdf {FINAL_DOCX}")
    print("=== DONE ===")
