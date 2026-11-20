"""Main assembly script for compiling the final internship report."""
import os
import sys
import re
import shutil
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

def assemble_document(toc_data=None, lof_data=None, lot_data=None):
    # Load original document
    doc = docx.Document(INPUT_DOCX)
    
    # 1. Clean up excessive blank paragraphs in front matter so each fits on 1 page
    p_idx = 0
    for s_idx, s in enumerate(doc.sections):
        sect_ps = []
        while p_idx < len(doc.paragraphs):
            p = doc.paragraphs[p_idx]
            sect_ps.append(p)
            p_idx += 1
            if p._p.xpath("./w:pPr/w:sectPr"):
                break
                
        # For sections ending with roman numerals (ii), (iii), (iv), (v), (vi)
        if len(sect_ps) > 1 and sect_ps[-1].text.strip() in ["(ii)", "(iii)", "(iv)", "(v)", "(vi)"]:
            i = len(sect_ps) - 2
            empty_to_remove = []
            while i >= 0 and not sect_ps[i].text.strip():
                empty_to_remove.append(sect_ps[i])
                i -= 1
            # Keep 1 empty paragraph, remove the excess
            for p_rem in empty_to_remove[1:]:
                p_rem._element.getparent().remove(p_rem._element)
        elif s_idx == 2:  # Company letterhead
            empty_to_remove = [p for p in sect_ps if not p.text.strip()]
            for p_rem in empty_to_remove[3:]:
                p_rem._element.getparent().remove(p_rem._element)

    # 2. Update Table of Contents (P190 to P219) if toc_data is provided
    if toc_data:
        # Update paragraph text in TOC
        for p in doc.paragraphs:
            txt = p.text.strip()
            # Check if this paragraph matches any TOC entry key
            for key, pg_num in toc_data.items():
                if txt.startswith(key):
                    # Replace run text with key + tab + page number
                    # Set tab stop or space
                    p.text = f"{key}\t{pg_num}"
                    # Reapply styling
                    if p.runs:
                        p.runs[0].font.name = "Times New Roman"
                        p.runs[0].font.size = Pt(11)
                        if "Chapter" in key or "Bibliography" in key:
                            p.runs[0].bold = True

    # 3. Update List of Figures (Table 3) if lof_data is provided
    if lof_data:
        t_lof = doc.tables[3]
        # Clear existing non-header rows
        while len(t_lof.rows) > 1:
            t_lof._tbl.remove(t_lof.rows[-1]._tr)
            
        for fig_no, fig_name, pg_num in lof_data:
            row = t_lof.add_row()
            cells = row.cells
            cells[0].text = fig_no
            cells[1].text = fig_name
            cells[2].text = str(pg_num)
            for c_idx, cell in enumerate(cells):
                set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.15
                if p.runs:
                    p.runs[0].font.name = "Times New Roman"
                    p.runs[0].font.size = Pt(9.5)
            # Set explicit cell widths
            cells[0].width = Inches(1.2)
            cells[1].width = Inches(4.3)
            cells[2].width = Inches(1.0)
        set_table_borders(t_lof, color="CBD5E0", sz="4", val="single")

    # 4. Update List of Tables (Table 4) if lot_data is provided
    if lot_data:
        t_lot = doc.tables[4]
        # Clear existing non-header rows
        while len(t_lot.rows) > 1:
            t_lot._tbl.remove(t_lot.rows[-1]._tr)
            
        for tbl_no, tbl_name, pg_num in lot_data:
            row = t_lot.add_row()
            cells = row.cells
            cells[0].text = tbl_no
            cells[1].text = tbl_name
            cells[2].text = str(pg_num)
            for c_idx, cell in enumerate(cells):
                set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in [0, 2] else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.15
                if p.runs:
                    p.runs[0].font.name = "Times New Roman"
                    p.runs[0].font.size = Pt(9.5)
            cells[0].width = Inches(1.2)
            cells[1].width = Inches(4.3)
            cells[2].width = Inches(1.0)
        set_table_borders(t_lot, color="CBD5E0", sz="4", val="single")

    # 5. Add Body Section (Section 9) with page restart at 1
    body_sec = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
    body_sec.header.is_linked_to_previous = False
    body_sec.footer.is_linked_to_previous = False
    
    # Page restart at 1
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

    # 6. Build All Chapters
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

if __name__ == "__main__":
    assemble_document()

