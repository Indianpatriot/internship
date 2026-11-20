import os
import fitz

doc = fitz.open("MCA462N_Internship_Report_Final.pdf")
os.makedirs("scratch/pdf_pages", exist_ok=True)

# Render figure pages: PDF 21, 22, 23, 25, 26
fig_pages = [21, 22, 23, 25, 26]
for p in fig_pages:
    page = doc[p - 1]
    pix = page.get_pixmap(dpi=150)
    out_path = f"scratch/pdf_pages/page_{p}.png"
    pix.save(out_path)
    print(f"Rendered PDF page {p} to {out_path} ({pix.width}x{pix.height})")

# Check for text overflow across all body pages
offset = 9
overflows = []
for p_idx in range(offset, len(doc)):
    page = doc[p_idx]
    rect = page.rect
    # Page width is 595 pt (A4), margins are roughly 54 pt left/right
    for block in page.get_text("blocks"):
        x0, y0, x1, y1, text, block_no, block_type = block
        if x1 > rect.width - 20: # Overflows beyond right margin
            overflows.append((p_idx + 1, x1, text[:30]))

if overflows:
    print("WARNING: Text overflows detected:", overflows)
else:
    print("OK: Zero text overflows across all pages!")
