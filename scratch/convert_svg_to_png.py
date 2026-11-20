"""Converts generated SVGs to 300 DPI PNG diagrams via PyMuPDF."""
import os
import subprocess
import fitz

SVG_DIR = "scratch/diagrams_svg"
PNG_DIR = "scratch/diagrams"
os.makedirs(PNG_DIR, exist_ok=True)

# 1. Run Node script
print("Running Node Graphviz generator...")
res = subprocess.run(["node", "scratch/generate_graphviz_diagrams.js"], capture_output=True, text=True)
if res.returncode != 0:
    print("Node error:", res.stderr)
    exit(1)
print(res.stdout)

# 2. Render each SVG to 300 DPI PNG
for fname in os.listdir(SVG_DIR):
    if fname.endswith(".svg"):
        svg_path = os.path.join(SVG_DIR, fname)
        base = os.path.splitext(fname)[0]
        png_path = os.path.join(PNG_DIR, base + ".png")
        
        doc = fitz.open(svg_path)
        page = doc[0]
        # 300 DPI pixmap
        pix = page.get_pixmap(dpi=300)
        pix.save(png_path)
        print(f"Rendered {png_path} ({pix.width}x{pix.height}) at 300 DPI")

print("All diagrams rendered successfully at 300 DPI!")

