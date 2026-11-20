"""Script to visually and structurally verify every page of the final PDF."""
import os
import fitz  # PyMuPDF

PDF_PATH = "MCA462N_Internship_Report_Final.pdf"
PAGES_PNG_DIR = "scratch/pdf_pages"
os.makedirs(PAGES_PNG_DIR, exist_ok=True)

def verify_pdf():
    doc = fitz.open(PDF_PATH)
    print(f"=== VERIFYING {PDF_PATH} ===")
    print(f"Total Pages: {len(doc)}")
    
    empty_pages = []
    page_summaries = []
    
    for p_idx, page in enumerate(doc):
        page_num = p_idx + 1
        text = page.get_text()
        rect = page.rect
        width, height = rect.width, rect.height
        
        # Check text spans and bounding boxes
        blocks = page.get_text("blocks")
        text_len = len(text.strip())
        
        # Render page to PNG for visual inspection
        pix = page.get_pixmap(dpi=150)
        png_path = os.path.join(PAGES_PNG_DIR, f"page_{page_num:02d}.png")
        pix.save(png_path)
        
        # Check if page is empty
        images = page.get_images()
        if text_len == 0 and len(images) == 0:
            empty_pages.append(page_num)
            
        first_line = text.split("\n")[0].strip() if text.strip() else "[NO TEXT]"
        last_line = text.strip().split("\n")[-1].strip() if text.strip() else "[NO TEXT]"
        
        page_summaries.append({
            "page": page_num,
            "text_len": text_len,
            "images": len(images),
            "first_line": first_line[:40],
            "last_line": last_line[:40],
            "png": png_path
        })
        
    print(f"\nRendered {len(doc)} pages to {PAGES_PNG_DIR}")
    print(f"Empty pages detected: {empty_pages if empty_pages else 'NONE (All pages have content)'}")
    
    # Print summary of first 12 pages and last 5 pages
    print("\n--- FRONT MATTER & INITIAL CHAPTER PAGES ---")
    for s in page_summaries[:12]:
        print(f"P{s['page']:02d}: text_len={s['text_len']:4d}, img={s['images']}, first={repr(s['first_line'])}, last={repr(s['last_line'])}")
        
    print("\n--- LAST 5 PAGES ---")
    for s in page_summaries[-5:]:
        print(f"P{s['page']:02d}: text_len={s['text_len']:4d}, img={s['images']}, first={repr(s['first_line'])}, last={repr(s['last_line'])}")

    return len(empty_pages) == 0

if __name__ == "__main__":
    verify_pdf()

