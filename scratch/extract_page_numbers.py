"""Extract page numbers of chapters, figures, and tables from the generated PDF."""
import re
import fitz  # PyMuPDF

PDF_PATH = "MCA462N_Internship_Report_Final.pdf"

def extract_headings_and_pages():
    doc = fitz.open(PDF_PATH)
    print("Total PDF pages:", len(doc))
    
    # We want to map:
    # 1. Front matter pages (roman numerals)
    # 2. Body pages (starts at 1)
    
    # Let us scan each page to find which page numbers are on which PDF page
    pdf_to_body_page = {}
    for p_idx, page in enumerate(doc):
        text = page.get_text()
        # Look at the footer (bottom of page)
        lines = [l.strip() for l in text.strip().split("\n") if l.strip()]
        last_line = lines[-1] if lines else ""
        first_line = lines[0] if lines else ""
        
        # Check if footer contains a decimal page number
        # Note: in LibreOffice, footer page numbers might appear at the very bottom or top of text
        # Let us search for isolated digits in lines
        page_num = None
        for line in lines[-3:] + lines[:3]:
            if line.isdigit():
                page_num = int(line)
                break
        pdf_to_body_page[p_idx + 1] = page_num
        print(f"PDF Page {p_idx + 1}: detected_num={page_num}, first={repr(first_line[:30])}, last={repr(last_line[:30])}")

    return doc

if __name__ == "__main__":
    extract_headings_and_pages()

