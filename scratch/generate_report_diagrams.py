"""Script to generate publication-quality architecture and design diagrams for the MCA Internship Report."""
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = "scratch/diagrams"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def set_style():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
    plt.rcParams["axes.edgecolor"] = "#333333"
    plt.rcParams["axes.linewidth"] = 0.8

# -------------------------------------------------------------
# 1. Figure 4.1: High-Level System Architecture
# -------------------------------------------------------------
def generate_fig_4_1():
    fig, ax = plt.subplots(figsize=(12, 10), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Title
    ax.text(50, 97, "High-Level System Architecture of Local RAG Question Paper Generator", 
            ha="center", va="center", fontsize=14, fontweight="bold", color="#1A365D")

    # Layer boxes
    layers = [
        {"y": 82, "h": 11, "title": "Presentation & Interaction Layer (Streamlit Web Application)", 
         "bg": "#EBF8FF", "border": "#3182CE", "items": [
             "Textbook & Syllabus Ingestion UI", "Topic-to-Chapter Mapping Review", 
             "Blueprint & Outcome Configuration", "Live Question Paper & Scheme Editor", 
             "Student & Faculty DOCX/PDF Exporter"
         ]},
        {"y": 66, "h": 12, "title": "Application Orchestration & Planning Layer", 
         "bg": "#E6FFFA", "border": "#319795", "items": [
             "Paper Blueprint Engine (Greedy Deficit Allocation)", "Exam Architecture Presets (50M / 100M Choice)", 
             "Unit-to-Source Mapping Engine", "Outcome & Taxonomy Budget Validator", 
             "Cumulative Totals & Deviation Analytics"
         ]},
        {"y": 48, "h": 14, "title": "Ingestion & Semantic Retrieval Subsystem", 
         "bg": "#F0FFF4", "border": "#38A169", "items": [
             "PyMuPDF Extraction & Header/Footer Stripping", "TOC-First & Font-Based Heading Detection", 
             "Section-Aware Sliding Window Chunker", "Multimodal Vector & Raster Figure Extractor", 
             "SentenceTransformer Embedding Engine (BAAI/bge-small-en-v1.5)", "CO Semantic Relevance Scorer"
         ]},
        {"y": 28, "h": 16, "title": "Generation & Pedagogical Validation Core", 
         "bg": "#FAF5FF", "border": "#805AD5", "items": [
             "Bloom's Cognitive Level (L1-L6) & KD Prompt Engine", "Local Ollama LLM Client (llama3.1:8b) with Inactivity Timeout", 
             "Deterministic Offline Mock Client", "Model Answer & OR Alternative Generator", 
             "Itemized Marking Scheme & Rubrics Generator", "Multi-Provider Grounded Diagram Fallback", 
             "Multi-Tier Quality Validator (Verb, Duplicate Sim < 0.85, Groundedness Ratio)"
         ]},
        {"y": 10, "h": 14, "title": "Persistence, Caching & Document Export Engine", 
         "bg": "#FFF5F5", "border": "#E53E3E", "items": [
             "SHA-256 Ingestion Disk Cache (.cache/ingestion)", "Prompt Hash Generation Cache (.cache/generation)", 
             "Figure Repository & Image Assets", "DOCX Export Engine (Fixed Table Widths & Soft Breakpoints)", 
             "PDF Export Engine (ReportLab Flowable Canvas, Anti-Overflow & Institutional Header)"
         ]},
    ]

    for layer in layers:
        y, h = layer["y"], layer["h"]
        # Outer box
        rect = patches.FancyBboxPatch((4, y), 92, h, boxstyle="round,pad=0.5,rounding_size=1.5",
                                     linewidth=1.5, edgecolor=layer["border"], facecolor=layer["bg"])
        ax.add_patch(rect)
        # Layer Header
        ax.text(6, y + h - 2.5, layer["title"], fontsize=11, fontweight="bold", color=layer["border"])
        
        # Sub-items
        items = layer["items"]
        n_items = len(items)
        if n_items <= 5:
            col_w = 90 / n_items
            for i, itm in enumerate(items):
                bx = 5 + i * col_w
                b_rect = patches.FancyBboxPatch((bx, y + 1.5), col_w - 1.5, h - 5.5,
                                               boxstyle="round,pad=0.2,rounding_size=0.8",
                                               linewidth=0.8, edgecolor="#A0AEC0", facecolor="#FFFFFF")
                ax.add_patch(b_rect)
                ax.text(bx + (col_w - 1.5)/2, y + 1.5 + (h - 5.5)/2, itm,
                        fontsize=7.5, ha="center", va="center", wrap=True, color="#2D3748")
        else:
            # 2 rows of items
            row1 = items[:3]
            row2 = items[3:]
            col_w1 = 90 / len(row1)
            for i, itm in enumerate(row1):
                bx = 5 + i * col_w1
                b_rect = patches.FancyBboxPatch((bx, y + h/2 - 1), col_w1 - 1.5, h/2 - 2,
                                               boxstyle="round,pad=0.2,rounding_size=0.8",
                                               linewidth=0.8, edgecolor="#A0AEC0", facecolor="#FFFFFF")
                ax.add_patch(b_rect)
                ax.text(bx + (col_w1 - 1.5)/2, y + h/2 - 1 + (h/2 - 2)/2, itm,
                        fontsize=7.5, ha="center", va="center", wrap=True, color="#2D3748")
            col_w2 = 90 / len(row2)
            for i, itm in enumerate(row2):
                bx = 5 + i * col_w2
                b_rect = patches.FancyBboxPatch((bx, y + 1.5), col_w2 - 1.5, h/2 - 2,
                                               boxstyle="round,pad=0.2,rounding_size=0.8",
                                               linewidth=0.8, edgecolor="#A0AEC0", facecolor="#FFFFFF")
                ax.add_patch(b_rect)
                ax.text(bx + (col_w2 - 1.5)/2, y + 1.5 + (h/2 - 2)/2, itm,
                        fontsize=7.5, ha="center", va="center", wrap=True, color="#2D3748")

    # Connectors between layers
    for cy in [82, 66, 48, 28]:
        ax.annotate("", xy=(50, cy), xytext=(50, cy + 1.5),
                    arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.5))
        ax.annotate("", xy=(25, cy), xytext=(25, cy + 1.5),
                    arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
        ax.annotate("", xy=(75, cy), xytext=(75, cy + 1.5),
                    arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_4_1_architecture.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

# -------------------------------------------------------------
# 2. Figure 4.2: Context Diagram (DFD Level 0)
# -------------------------------------------------------------
def generate_fig_4_2():
    fig, ax = plt.subplots(figsize=(11, 7), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 95, "Context Diagram (DFD Level 0) of Local RAG Question Paper Generator", 
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1A365D")

    # Central Process
    circ = patches.Circle((50, 50), 16, edgecolor="#2B6CB0", facecolor="#EBF8FF", linewidth=2.0)
    ax.add_patch(circ)
    ax.text(50, 53, "0.0\nLocal RAG Question\nPaper Generator", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#2B6CB0")
    ax.text(50, 42, "[Streamlit + BGE +\nOllama System]", ha="center", va="center",
            fontsize=8, color="#4A5568")

    # External Entities
    # 1. Faculty / Educator (Left)
    rect_f = patches.Rectangle((5, 36), 18, 28, edgecolor="#2C5282", facecolor="#F7FAFC", linewidth=1.5)
    ax.add_patch(rect_f)
    ax.text(14, 60, "Faculty /\nEducator", ha="center", va="center", fontsize=10, fontweight="bold", color="#2C5282")
    ax.text(14, 46, "(Examiner /\nQuestion Setter)", ha="center", va="center", fontsize=8, color="#718096")

    # 2. Local Ollama LLM Service (Top Right)
    rect_llm = patches.Rectangle((75, 62), 20, 24, edgecolor="#805AD5", facecolor="#FAF5FF", linewidth=1.5)
    ax.add_patch(rect_llm)
    ax.text(85, 78, "Local Ollama LLM\nService", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#805AD5")
    ax.text(85, 69, "llama3.1:8b\n(Offline REST API)", ha="center", va="center", fontsize=8, color="#4A5568")

    # 3. Local File System & Document Exports (Bottom Right)
    rect_fs = patches.Rectangle((75, 14), 20, 24, edgecolor="#38A169", facecolor="#F0FFF4", linewidth=1.5)
    ax.add_patch(rect_fs)
    ax.text(85, 30, "Local Storage &\nExport Artifacts", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#38A169")
    ax.text(85, 21, ".docx, .pdf,\n.cache/, figures/", ha="center", va="center", fontsize=8, color="#4A5568")

    # Data flows
    # Faculty -> System (Inputs)
    ax.annotate("", xy=(34, 55), xytext=(23, 55),
                arrowprops=dict(arrowstyle="->", color="#2B6CB0", lw=1.5))
    ax.text(28.5, 59, "Textbooks (PDF),\nSyllabus, BT/CO Weights,\nPreset & Marks Config",
            ha="center", va="bottom", fontsize=7.5, color="#2B6CB0", fontweight="semibold")

    # System -> Faculty (Outputs)
    ax.annotate("", xy=(23, 45), xytext=(34, 45),
                arrowprops=dict(arrowstyle="->", color="#2C5282", lw=1.5))
    ax.text(28.5, 41, "Draft Question Paper,\nModel Answers, Marking Scheme,\nVerification Flags, Totals",
            ha="center", va="top", fontsize=7.5, color="#2C5282", fontweight="semibold")

    # System <-> Ollama LLM
    ax.annotate("", xy=(75, 75), xytext=(63, 62),
                arrowprops=dict(arrowstyle="->", color="#805AD5", lw=1.4))
    ax.text(67, 72, "Prompt (Context,\nBT Verb, Marks)", ha="right", va="center", fontsize=7.5, color="#805AD5")

    ax.annotate("", xy=(61, 58), xytext=(75, 68),
                arrowprops=dict(arrowstyle="->", color="#805AD5", lw=1.4))
    ax.text(71, 60, "Generated Q, A,\nRubrics JSON", ha="left", va="center", fontsize=7.5, color="#805AD5")

    # System <-> Local Storage / Exports
    ax.annotate("", xy=(75, 26), xytext=(63, 40),
                arrowprops=dict(arrowstyle="->", color="#38A169", lw=1.4))
    ax.text(66, 31, "Save Ingestion Cache,\nExport DOCX / PDF", ha="right", va="center", fontsize=7.5, color="#38A169")

    ax.annotate("", xy=(60, 44), xytext=(75, 32),
                arrowprops=dict(arrowstyle="->", color="#38A169", lw=1.4))
    ax.text(72, 40, "Load Cached Chunks,\nExtracted Figures", ha="left", va="center", fontsize=7.5, color="#38A169")

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_4_2_context_diagram.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

# -------------------------------------------------------------
# 3. Figure 5.1: Level 1 Data Flow Diagram (DFD Level 1)
# -------------------------------------------------------------
def generate_fig_5_1():
    fig, ax = plt.subplots(figsize=(13, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "Level 1 Data Flow Diagram (DFD) of Generation & Evaluation Pipeline", 
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1A365D")

    # Processes
    procs = [
        {"id": "1.0", "name": "PDF Ingestion &\nStructure Parsing", "x": 18, "y": 78},
        {"id": "2.0", "name": "Semantic Embedding &\nCO Scoring (BGE)", "x": 50, "y": 78},
        {"id": "3.0", "name": "Deficit-Based Blueprint\nGreedy Allocation", "x": 82, "y": 78},
        {"id": "4.0", "name": "Passage Retrieval &\nContext Assembly", "x": 18, "y": 42},
        {"id": "5.0", "name": "Question, Answer &\nScheme Generation", "x": 50, "y": 42},
        {"id": "6.0", "name": "Multi-Tier Quality\nValidation & Retry", "x": 82, "y": 42},
        {"id": "7.0", "name": "Dual-Format Document\nExport (DOCX / PDF)", "x": 50, "y": 12},
    ]

    for p in procs:
        circ = patches.Circle((p["x"], p["y"]), 8.5, edgecolor="#2B6CB0", facecolor="#EBF8FF", linewidth=1.4)
        ax.add_patch(circ)
        ax.text(p["x"], p["y"] + 3, p["id"], ha="center", va="center", fontsize=9, fontweight="bold", color="#2B6CB0")
        ax.text(p["x"], p["y"] - 2, p["name"], ha="center", va="center", fontsize=7.2, color="#1A202C")

    # Data Stores (Open-ended parallel lines)
    stores = [
        {"id": "D1", "name": "Textbook Chunks & Figure Repo", "x": 34, "y": 62, "w": 32, "h": 6},
        {"id": "D2", "name": "Blueprint Slots & Target Weights", "x": 66, "y": 62, "w": 30, "h": 6},
        {"id": "D3", "name": "Validated Questions & Schemes", "x": 34, "y": 27, "w": 32, "h": 6},
    ]

    for s in stores:
        # Draw top and bottom lines
        x, y, w, h = s["x"], s["y"], s["w"], s["h"]
        ax.plot([x - w/2, x + w/2], [y + h/2, y + h/2], color="#2C5282", lw=1.5)
        ax.plot([x - w/2, x + w/2], [y - h/2, y - h/2], color="#2C5282", lw=1.5)
        rect = patches.Rectangle((x - w/2, y - h/2), w, h, facecolor="#F7FAFC", edgecolor="none")
        ax.add_patch(rect)
        ax.text(x - w/2 + 3, y, s["id"], ha="center", va="center", fontsize=8.5, fontweight="bold", color="#2C5282")
        ax.text(x + 2, y, s["name"], ha="center", va="center", fontsize=7.5, color="#2D3748")

    # Arrows connecting processes and data stores
    # 1.0 -> 2.0
    ax.annotate("", xy=(41.5, 78), xytext=(26.5, 78), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(34, 80.5, "Text Chunks", ha="center", va="bottom", fontsize=7, color="#4A5568")

    # 2.0 -> D1
    ax.annotate("", xy=(38, 65), xytext=(46, 70), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(45, 65, "Scored Chunks", ha="left", va="bottom", fontsize=7, color="#4A5568")

    # 3.0 -> D2
    ax.annotate("", xy=(72, 65), xytext=(78, 70), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(78, 65, "Allocated Slots", ha="right", va="bottom", fontsize=7, color="#4A5568")

    # D1 & D2 -> 4.0
    ax.annotate("", xy=(22, 50.5), xytext=(28, 59), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.annotate("", xy=(24, 48), xytext=(60, 59), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(18, 55, "Unit Chunks &\nSlot Metadata", ha="center", va="center", fontsize=7, color="#4A5568")

    # 4.0 -> 5.0
    ax.annotate("", xy=(41.5, 42), xytext=(26.5, 42), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(34, 44.5, "Prompt Context", ha="center", va="bottom", fontsize=7, color="#4A5568")

    # 5.0 -> 6.0
    ax.annotate("", xy=(73.5, 42), xytext=(58.5, 42), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(66, 44.5, "Draft Q&A", ha="center", va="bottom", fontsize=7, color="#4A5568")

    # 6.0 -> 5.0 (Validation Failure Retry)
    ax.annotate("", xy=(56, 37), xytext=(76, 37), arrowprops=dict(arrowstyle="->", color="#E53E3E", lw=1.2, ls="--"))
    ax.text(66, 35, "Retry if Invalid", ha="center", va="top", fontsize=7, color="#E53E3E")

    # 6.0 -> D3
    ax.annotate("", xy=(48, 28), xytext=(76, 36), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(64, 29, "Verified Records", ha="center", va="top", fontsize=7, color="#4A5568")

    # D3 -> 7.0
    ax.annotate("", xy=(50, 20.5), xytext=(50, 24), arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.2))
    ax.text(52, 22.5, "Paper Records", ha="left", va="center", fontsize=7, color="#4A5568")

    # External Entity: Faculty
    rect_fac = patches.Rectangle((2, 88), 16, 8, edgecolor="#2C5282", facecolor="#EDF2F7", lw=1.2)
    ax.add_patch(rect_fac)
    ax.text(10, 92, "Faculty / Teacher", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#2C5282")
    ax.annotate("", xy=(18, 86.5), xytext=(10, 88), arrowprops=dict(arrowstyle="->", color="#2C5282", lw=1.2))
    ax.annotate("", xy=(75, 84), xytext=(18, 92), arrowprops=dict(arrowstyle="->", color="#2C5282", lw=1.2))

    # External Entity: Ollama LLM
    rect_llm = patches.Rectangle((42, 54), 16, 6, edgecolor="#805AD5", facecolor="#FAF5FF", lw=1.2)
    ax.add_patch(rect_llm)
    ax.text(50, 57, "Ollama (Llama 3.1)", ha="center", va="center", fontsize=8, fontweight="bold", color="#805AD5")
    ax.annotate("", xy=(50, 50.5), xytext=(50, 54), arrowprops=dict(arrowstyle="<->", color="#805AD5", lw=1.2))

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_5_1_dfd_level1.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

# -------------------------------------------------------------
# 4. Figure 5.2: Sequence Diagram
# -------------------------------------------------------------
def generate_fig_5_2():
    fig, ax = plt.subplots(figsize=(13, 10), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 97, "End-to-End Question Generation, Validation & Retry Sequence Diagram", 
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1A365D")

    # Lifelines
    lifelines = [
        {"name": "Faculty / UI", "x": 10},
        {"name": "Blueprint\nEngine", "x": 26},
        {"name": "Retrieval\n(CoMapper)", "x": 42},
        {"name": "Generation\nCore", "x": 58},
        {"name": "Local LLM\n(Ollama)", "x": 74},
        {"name": "Quality\nValidator", "x": 90},
    ]

    for line in lifelines:
        x = line["x"]
        # Header box
        rect = patches.FancyBboxPatch((x - 6, 88), 12, 6, boxstyle="round,pad=0.2,rounding_size=0.5",
                                     edgecolor="#2B6CB0", facecolor="#EBF8FF", lw=1.2)
        ax.add_patch(rect)
        ax.text(x, 91, line["name"], ha="center", va="center", fontsize=8, fontweight="bold", color="#2B6CB0")
        # Vertical dotted line
        ax.plot([x, x], [88, 8], color="#CBD5E0", linestyle="--", lw=1.2)

    # Sequence steps (arrows and labels)
    steps = [
        {"y": 84, "from": 10, "to": 26, "label": "1: build_blueprint(preset=100, weights)", "type": "call"},
        {"y": 80, "from": 26, "to": 10, "label": "2: returns slots (unit, co, level, marks)", "type": "ret"},
        {"y": 75, "from": 10, "to": 58, "label": "3: generate_full_paper(chunks, blueprint)", "type": "call"},
        {"y": 70, "from": 58, "to": 42, "label": "4: select_chunks_for_unit(unit, book_id)", "type": "call"},
        {"y": 66, "from": 42, "to": 58, "label": "5: returns top-ranked context chunks", "type": "ret"},
        {"y": 61, "from": 58, "to": 74, "label": "6: generate_question(prompt, BT verb, marks)", "type": "call"},
        {"y": 56, "from": 74, "to": 58, "label": "7: returns draft question stem", "type": "ret"},
        {"y": 51, "from": 58, "to": 90, "label": "8: validate_question(stem, verb, context)", "type": "call"},
        {"y": 46, "from": 90, "to": 58, "label": "9: validation fail (e.g. duplicate / deictic)", "type": "ret_fail"},
        {"y": 41, "from": 58, "to": 74, "label": "10: retry generate_question(prompt, attempt 2)", "type": "call"},
        {"y": 36, "from": 74, "to": 58, "label": "11: returns revised valid stem", "type": "ret"},
        {"y": 31, "from": 58, "to": 74, "label": "12: generate_answer & scheme(stem, context)", "type": "call"},
        {"y": 26, "from": 74, "to": 58, "label": "13: returns model answer + criteria JSON", "type": "ret"},
        {"y": 21, "from": 58, "to": 90, "label": "14: validate_marking_scheme(marks sum, reasons)", "type": "call"},
        {"y": 16, "from": 90, "to": 58, "label": "15: scheme ok (with diagram fallback if needed)", "type": "ret"},
        {"y": 11, "from": 58, "to": 10, "label": "16: returns complete paper records", "type": "ret"},
    ]

    for st in steps:
        y = st["y"]
        x1 = st["from"]
        x2 = st["to"]
        color = "#2B6CB0"
        ls = "-"
        if st["type"] == "ret":
            color = "#4A5568"
            ls = ":"
        elif st["type"] == "ret_fail":
            color = "#E53E3E"
            ls = ":"
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.2, linestyle=ls))
        mid_x = (x1 + x2) / 2
        ax.text(mid_x, y + 1.2, st["label"], ha="center", va="bottom", fontsize=7.2, color=color, fontweight="semibold")

    # Activation boxes on lifelines
    activations = [
        {"x": 10, "y1": 84, "y2": 11},
        {"x": 26, "y1": 84, "y2": 80},
        {"x": 58, "y1": 75, "y2": 11},
        {"x": 42, "y1": 70, "y2": 66},
        {"x": 74, "y1": 61, "y2": 26},
        {"x": 90, "y1": 51, "y2": 16},
    ]
    for act in activations:
        rect = patches.Rectangle((act["x"] - 0.8, act["y2"]), 1.6, act["y1"] - act["y2"],
                                 facecolor="#E2E8F0", edgecolor="#718096", lw=0.8)
        ax.add_patch(rect)

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_5_2_sequence_diagram.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

# -------------------------------------------------------------
# 5. Figure 5.3: Module Interaction Diagram
# -------------------------------------------------------------
def generate_fig_5_3():
    fig, ax = plt.subplots(figsize=(12, 8.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "Module Interaction & Package Architecture Diagram", 
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1A365D")

    # Central Contracts Box
    rect_c = patches.FancyBboxPatch((36, 42), 28, 16, boxstyle="round,pad=0.5,rounding_size=1.0",
                                    edgecolor="#2B6CB0", facecolor="#EBF8FF", lw=1.8)
    ax.add_patch(rect_c)
    ax.text(50, 53, "contracts.py\n(Shared Types & Schemas)", ha="center", va="center",
            fontsize=10, fontweight="bold", color="#2B6CB0")
    ax.text(50, 46, "Slot, QuestionRecord, MarkingScheme,\nFigure, Weights, Presets",
            ha="center", va="center", fontsize=7.5, color="#4A5568")

    # Surrounding Packages
    packages = [
        {"name": "ingestion/", "files": "pdf_extract, heading_detect,\nchunker, library, figures",
         "x": 8, "y": 70, "w": 26, "h": 15, "color": "#319795", "bg": "#E6FFFA"},
        {"name": "retrieval/", "files": "co_mapper, sources,\nfigure_search, llm_mapper",
         "x": 66, "y": 70, "w": 26, "h": 15, "color": "#38A169", "bg": "#F0FFF4"},
        {"name": "blueprint.py & presets", "files": "build_blueprint, paper_preset,\ntotals, revised_taxonomy",
         "x": 8, "y": 18, "w": 26, "h": 15, "color": "#805AD5", "bg": "#FAF5FF"},
        {"name": "generation/", "files": "generator, prompts, ollama_client,\nscheme_generator, diagram_fallback",
         "x": 66, "y": 18, "w": 26, "h": 15, "color": "#DD6B20", "bg": "#FFFAF0"},
        {"name": "Presentation & Export", "files": "app.py (Streamlit UI)\nexport_utils.py (DOCX & PDF)",
         "x": 36, "y": 78, "w": 28, "h": 14, "color": "#E53E3E", "bg": "#FFF5F5"},
    ]

    for p in packages:
        rect = patches.FancyBboxPatch((p["x"], p["y"]), p["w"], p["h"],
                                     boxstyle="round,pad=0.3,rounding_size=1.0",
                                     edgecolor=p["color"], facecolor=p["bg"], lw=1.4)
        ax.add_patch(rect)
        ax.text(p["x"] + p["w"]/2, p["y"] + p["h"] - 3.5, p["name"],
                ha="center", va="center", fontsize=9.5, fontweight="bold", color=p["color"])
        ax.text(p["x"] + p["w"]/2, p["y"] + 4, p["files"],
                ha="center", va="center", fontsize=7.5, color="#2D3748")

        # Arrows connecting to contracts
        cx_pkg = p["x"] + p["w"]/2
        cy_pkg = p["y"] + p["h"]/2
        ax.annotate("", xy=(50, 50), xytext=(cx_pkg, cy_pkg),
                    arrowprops=dict(arrowstyle="->", color=p["color"], lw=1.2, linestyle="-"))

    # Cross package arrows
    # Ingestion -> Retrieval
    ax.annotate("", xy=(66, 77), xytext=(34, 77),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.2, linestyle="--"))
    ax.text(50, 75, "Chunks & Figures", ha="center", va="top", fontsize=7, color="#718096")

    # Blueprint -> Generation
    ax.annotate("", xy=(66, 25), xytext=(34, 25),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.2, linestyle="--"))
    ax.text(50, 23, "Blueprint Slots", ha="center", va="top", fontsize=7, color="#718096")

    # Generation -> Export
    ax.annotate("", xy=(50, 78), xytext=(70, 33),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.2, linestyle="--"))
    ax.text(63, 56, "Paper Records", ha="center", va="center", fontsize=7, color="#718096")

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_5_3_module_interaction.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

# -------------------------------------------------------------
# 6. Figure 5.4: Core Data Models Diagram
# -------------------------------------------------------------
def generate_fig_5_4():
    fig, ax = plt.subplots(figsize=(13, 9.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "Core Data Models, Schemas & Entity Relationships", 
            ha="center", va="center", fontsize=13, fontweight="bold", color="#1A365D")

    entities = [
        {"name": "PaperPreset", "fields": [
            "+ name: str", "+ units: list[UnitPlan]", "+ has_choice: bool",
            "+ attempt_marks: int", "+ generated_marks: int"
        ], "x": 6, "y": 66, "w": 25, "h": 22, "color": "#2B6CB0", "bg": "#EBF8FF"},

        {"name": "Slot (TypedDict)", "fields": [
            "+ unit: int", "+ question_no: int", "+ sub_index: int|str",
            "+ co: str (e.g. CO1)", "+ level: str (L1-L6)", "+ marks: int",
            "+ alternative_group: Optional[str]", "+ kd: str (KnowledgeDim)"
        ], "x": 37, "y": 64, "w": 27, "h": 26, "color": "#805AD5", "bg": "#FAF5FF"},

        {"name": "QuestionRecord (TypedDict)", "fields": [
            "+ id: str (e.g. 1(a))", "+ question: str", "+ answer: str",
            "+ answer_alternatives: list[str]", "+ level: str", "+ co: str",
            "+ marks: int", "+ book_id: str", "+ chapter: str|int",
            "+ page: int", "+ valid: bool", "+ reason: str",
            "+ marking_scheme: MarkingScheme"
        ], "x": 70, "y": 56, "w": 27, "h": 36, "color": "#38A169", "bg": "#F0FFF4"},

        {"name": "MarkingScheme (TypedDict)", "fields": [
            "+ total_marks: int|float", "+ criteria: list[SchemeCriterion]",
            "+ notes: Optional[str]", "+ is_fallback: bool",
            "+ reference_figures: list[Figure]", "+ diagram_fallback: str"
        ], "x": 70, "y": 14, "w": 27, "h": 26, "color": "#D69E2E", "bg": "#FFFFF0"},

        {"name": "SchemeCriterion (TypedDict)", "fields": [
            "+ no: int", "+ criterion: str", "+ expected: str",
            "+ marks: int|float", "+ kind: str (definition, diagram..)",
            "+ reason: str (pedagogical justification)",
            "+ partial_credit: Optional[str]", "+ diagram_fallback: str"
        ], "x": 37, "y": 14, "w": 27, "h": 32, "color": "#DD6B20", "bg": "#FFFAF0"},

        {"name": "Figure (TypedDict)", "fields": [
            "+ figure_id: str", "+ book_id: str", "+ page: int",
            "+ bbox: tuple[float, 4]", "+ image_path: str",
            "+ caption: str", "+ kind: raster|vector", "+ width/height: int"
        ], "x": 6, "y": 16, "w": 25, "h": 28, "color": "#319795", "bg": "#E6FFFA"},
    ]

    for ent in entities:
        x, y, w, h = ent["x"], ent["y"], ent["w"], ent["h"]
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                                     edgecolor=ent["color"], facecolor=ent["bg"], lw=1.4)
        ax.add_patch(rect)
        # Header banner
        header_rect = patches.FancyBboxPatch((x, y + h - 5.5), w, 5.5,
                                             boxstyle="round,pad=0.2,rounding_size=0.8",
                                             edgecolor=ent["color"], facecolor=ent["color"], lw=1.4)
        ax.add_patch(header_rect)
        ax.text(x + w/2, y + h - 2.8, ent["name"], ha="center", va="center",
                fontsize=9, fontweight="bold", color="#FFFFFF")

        # Fields
        for i, fld in enumerate(ent["fields"]):
            ax.text(x + 1.5, y + h - 7.5 - i * 2.3, fld, fontsize=7.2, color="#2D3748")

    # Cardinality / Association Arrows
    # Preset -> Slot
    ax.annotate("", xy=(37, 76), xytext=(31, 76),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
    ax.text(34, 77.5, "1 .. *", ha="center", va="bottom", fontsize=7.5, color="#4A5568")

    # Slot -> QuestionRecord
    ax.annotate("", xy=(70, 76), xytext=(64, 76),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
    ax.text(67, 77.5, "1 .. 1", ha="center", va="bottom", fontsize=7.5, color="#4A5568")

    # QuestionRecord -> MarkingScheme
    ax.annotate("", xy=(83.5, 40), xytext=(83.5, 56),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
    ax.text(85, 48, "1 .. 1", ha="left", va="center", fontsize=7.5, color="#4A5568")

    # MarkingScheme -> SchemeCriterion
    ax.annotate("", xy=(64, 28), xytext=(70, 28),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
    ax.text(67, 29.5, "1 .. *", ha="center", va="bottom", fontsize=7.5, color="#4A5568")

    # SchemeCriterion / MarkingScheme -> Figure
    ax.annotate("", xy=(31, 28), xytext=(37, 28),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
    ax.text(34, 29.5, "0 .. *", ha="center", va="bottom", fontsize=7.5, color="#4A5568")

    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig_5_4_data_models.png")
    fig.savefig(path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print("Generated:", path)

if __name__ == "__main__":
    set_style()
    generate_fig_4_1()
    generate_fig_4_2()
    generate_fig_5_1()
    generate_fig_5_2()
    generate_fig_5_3()
    generate_fig_5_4()

