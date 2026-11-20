"""Apply all required fixes to generate_report_p1.py, generate_report_p2.py, and run_full_assembly.py."""
import re

# ─────────────────────────────────────────────
# PART 1: generate_report_p1.py
# ─────────────────────────────────────────────
with open("scratch/generate_report_p1.py", "r", encoding="utf-8") as f:
    p1 = f.read()

# 1a. Remove "dozens of hours per course per semester"
p1 = p1.replace(
    "and extensive time investment\u2014often requiring dozens of hours per course per semester.",
    "and extensive time investment\u2014representing a significant and recurring investment of faculty effort."
)

# 1b. Fix Section 1.2 Background — Remove NBA CO rule attribution
p1 = p1.replace(
    "Concurrently, the National Board of Accreditation (NBA) guidelines for postgraduate technical programmes (such as MCA) stipulate that every course must define 4 to 6 Course Outcomes (COs) mapped to overarching Programme Outcomes (POs). Assessment instruments must provide verifiable empirical proof of outcome attainment.",
    "Concurrently, institutional guidelines for this system require that every course define between 4 and 6 Course Outcomes (the range MIN_COS=4, MAX_COS=6 is an institutional configuration parameter) mapped to overarching Programme Outcomes (POs). Assessment instruments must provide verifiable evidence of outcome attainment."
)

# 1c. Fix Table 2.1 — Remove $0.03–$0.15 pricing
p1 = p1.replace(
    "\"High recurring cost ($0.03-$0.15 / 1k tokens)\"",
    "\"Recurring cost (per-token pricing varies by provider and model tier)\""
)

# 1d. Fix NFR-02 validation mechanism
p1 = p1.replace(
    "\"Network traffic monitoring; air-gapped test execution.\"",
    "\"Default Ollama provider makes no external network calls; optional cloud providers (OpenAI, Gemini) are disabled by default and require explicit configuration.\""
)

# 1e. Qualify Communication Interface
p1 = p1.replace(
    "\"Strict local loopback IPC (127.0.0.1); zero external internet communication during question paper generation or export.\"",
    "\"Default operation uses strict local loopback IPC (127.0.0.1) with no external internet communication. Optional diagram fallback providers (openai, gemini) exist but are disabled by default and require explicit API key configuration.\""
)

# 1f. Fix in-text citations — author-year → IEEE [n]
p1 = p1.replace(
    "Traditional automated question generation (AQG) systems relied predominantly on rule-based syntactic transformations and template filling. Mitkov et al. (2006) demonstrated semantic-relation approaches to extract multiple-choice question stems from electronic textbooks, but noted severe limitations in syntactic flexibility and higher-order reasoning. With the advent of deep learning, sequence-to-sequence neural architectures and transformer-based pretrained models (Vaswani et al., 2017) revolutionized natural language generation.",
    "Traditional automated question generation (AQG) systems relied predominantly on rule-based syntactic transformations and template filling. Mitkov et al. [15] demonstrated semantic-relation approaches to extract multiple-choice question stems from electronic textbooks, but noted severe limitations in syntactic flexibility and higher-order reasoning. With the advent of deep learning, sequence-to-sequence neural architectures and transformer-based pretrained models [6] revolutionized natural language generation."
)
p1 = p1.replace(
    "In 2020, Lewis et al. introduced Retrieval-Augmented Generation (RAG), combining a pretrained dense retriever with a sequence-to-sequence generator. RAG allows language models to dynamically query non-parametric knowledge repositories (such as vectorized document collections), achieving state-of-the-art performance on knowledge-intensive benchmarks while mitigating catastrophic hallucinations. Reimers and Gurevych (2019) introduced Sentence-BERT (SBERT), demonstrating that Siamese and triplet network structures drastically accelerate semantic similarity comparisons by deriving semantically meaningful sentence embeddings in low-dimensional vector space. Xiao et al. (2023) advanced dense representation learning with the BAAI General Embedding (BGE) family, showing that BAAI/bge-small-en-v1.5 achieves exceptional retrieval accuracy and ranking performance across diverse English academic corpora while maintaining a compact parameter footprint (33M parameters) suitable for local CPU and consumer GPU inference.",
    "In 2020, Lewis et al. [1] introduced Retrieval-Augmented Generation (RAG), combining a pretrained dense retriever with a sequence-to-sequence generator. RAG allows language models to dynamically query non-parametric knowledge repositories (such as vectorized document collections), achieving state-of-the-art performance on knowledge-intensive benchmarks while mitigating catastrophic hallucinations. Reimers and Gurevych [5] introduced Sentence-BERT (SBERT), demonstrating that Siamese and triplet network structures drastically accelerate semantic similarity comparisons by deriving semantically meaningful sentence embeddings in low-dimensional vector space. Xiao et al. [4] advanced dense representation learning with the BAAI General Embedding (BGE) family, showing that BAAI/bge-small-en-v1.5 achieves exceptional retrieval accuracy and ranking performance across diverse English academic corpora while maintaining a compact parameter footprint (33M parameters) suitable for local CPU and consumer GPU inference."
)
p1 = p1.replace(
    "The release of Meta AI's open-weights foundation models, culminating in Llama 3 and Llama 3.1 (Touvron et al., 2023; Meta AI, 2024), demonstrated that highly quantized 8-billion parameter models (such as llama3.1:8b quantized to 4-bit GGUF) match or exceed previous generation 70B parameter models in instruction following, factual reasoning, and contextual synthesis. The Ollama project provided a high-performance local serving runtime utilizing llama.cpp, enabling local HTTP inference with unified KV-cache management, Flash Attention, and memory quantization. Simultaneously, national accreditation frameworks established by the National Board of Accreditation (NBA, 2021) and the All-India Council for Technical Education (AICTE, 2018) formalized the requirement that university examinations must align with revised Bloom's Taxonomy levels (Anderson & Krathwohl, 2001), establishing clear cognitive thresholds across engineering curricula.",
    "The release of Meta AI's open-weights foundation models, culminating in Llama 3 and Llama 3.1 [7], demonstrated that highly quantized 8-billion parameter models (such as llama3.1:8b quantized to 4-bit GGUF) match or exceed previous generation 70B parameter models in instruction following, factual reasoning, and contextual synthesis. The Ollama project [12] provided a high-performance local serving runtime utilizing llama.cpp, enabling local HTTP inference with unified KV-cache management, Flash Attention, and memory quantization. Simultaneously, accreditation and educational frameworks [3, 10] formalized the requirement that university examinations must align with revised Bloom's Taxonomy levels [3], establishing clear cognitive thresholds across engineering curricula."
)

with open("scratch/generate_report_p1.py", "w", encoding="utf-8") as f:
    f.write(p1)
print("p1.py fixed.")

# ─────────────────────────────────────────────
# PART 2: generate_report_p2.py
# ─────────────────────────────────────────────
with open("scratch/generate_report_p2.py", "r", encoding="utf-8") as f:
    p2 = f.read()

# 2a. Add "simplified excerpts" note in Chapter 6 intro paragraph
p2 = p2.replace(
    "\"This section presents core algorithmic implementations extracted directly from the production repository, detailing the greedy blueprint allocator, unit source filtering, generation retry loop, marking scheme validation, diagram fallback logic, and anti-overflow document layout mechanisms.\"",
    "\"This section presents simplified excerpts from core algorithmic implementations in the production repository, illustrating key patterns in the greedy blueprint allocator, unit source filtering, generation retry loop, marking scheme validation, diagram fallback logic, and anti-overflow document layout mechanisms. The snippets omit imports, logging, and error-handling present in the production code.\""
)

# 2b. Fix Snippet 6.3 caption — add "Simplified Excerpt"
p2 = p2.replace(
    "\"Snippet 6.3: Question Generation, Validation & Retry Loop (generation/generator.py)\"",
    "\"Snippet 6.3: Simplified Excerpt \u2014 Question Generation, Validation & Retry Loop (generation/generator.py)\""
)

# 2c. Fix Snippet 6.3 code — fix signature (add unit_sources, remove max_retries) and add note
p2 = p2.replace(
    'code_s3 = """def generate_paper_by_slots(chunks, blueprint, outcomes, client, max_retries=3):',
    'code_s3 = """# Note: excerpted and simplified; full implementation in generation/generator.py\ndef generate_paper_by_slots(chunks, blueprint, unit_sources, outcomes, client):'
)

# 2d. Fix TC-EX-02 — wrong institution header string
p2 = p2.replace(
    "\"Institution header \\'RVCE CoE - AIML boston as centre\\' appears on every page\"",
    "\"Institution header string from config.INSTITUTION_NAME appears on every page of exported documents\""
)

# 2e. Delete TC-HW-01 and TC-HW-02 rows
p2 = p2.replace(
    '        [\"TC-HW-01\", \"TC-Hardware-Thermal-01\", \"4-hour sustained generation\", \"Model maintains residency in 4GB VRAM without memory leaks or throttling\", \"To be filled after execution\"],\n        [\"TC-HW-02\", \"TC-Hardware-MultiScreen-02\", \"Dual-monitor display test\", \"Streamlit dashboard renders responsively across 1080p and 4K displays\", \"To be filled after execution\"],\n',
    ''
)

# 2f. Fix pytest duration: 33.48 → 22.55 seconds
p2 = p2.replace(
    "\"The automated test suite comprises 259 tests organized across 18 specialized test modules in tests/. Executed via pytest in the Python 3.12 virtual environment, the entire suite completes in 33.48 seconds with zero failures (100% pass rate). Table 7.2 presents the module-wise distribution of passing tests.\"",
    "\"The automated test suite comprises 259 tests organized across 18 specialized test modules in tests/. Executed via pytest in the Python 3.12 virtual environment, the entire suite completes in approximately 22.55 seconds with zero failures (100% pass rate). Table 7.2 presents the module-wise distribution of passing tests.\""
)
# Also fix in Table 7.2 footer row
p2 = p2.replace(
    "\"Comprehensive System Verification (Duration: 33.48s)\"",
    "\"Comprehensive System Verification (Duration: ~22.55s)\""
)

# 2g. Fix Chapter 8 Conclusion — remove unsupported claims
p2 = p2.replace(
    "\"Empirical validation across 259 automated test cases demonstrates complete software reliability, zero margin overflow, and deterministic mathematical balancing. The deployment of this prototype significantly reduces faculty preparation time from multiple days to under ten minutes while eliminating subjective cognitive biases, setting a strong benchmark for privacy-preserving AI in higher education.\"",
    "\"The 259 automated test cases verify correctness of blueprint allocation, Bloom\\u2019s verb enforcement, duplicate detection, marking scheme point sums, diagram fallback resilience, and document layout margin containment. The resulting prototype demonstrates that outcome-aligned, locally-executed examination generation is technically feasible without cloud dependencies or recurring cost, reducing the mechanical steps of paper assembly while preserving full faculty control over content and difficulty.\""
)

# 2h. Fix Chapter 9 heading — split from "Future Enhancements Appendix"
p2 = p2.replace(
    'add_h1(doc, "Chapter 9: Future Enhancements Appendix")',
    'add_h1(doc, "Chapter 9: Future Enhancements")'
)
# Insert a page break + Appendix heading before "Appendix A"
p2 = p2.replace(
    '    add_h2(doc, "Appendix A: Sample System Prompts")',
    '    doc.add_page_break()\n    add_h1(doc, "Appendix")\n    add_h2(doc, "Appendix A: Sample System Prompts")'
)

with open("scratch/generate_report_p2.py", "w", encoding="utf-8") as f:
    f.write(p2)
print("p2.py fixed.")

# ─────────────────────────────────────────────
# PART 3: run_full_assembly.py — TOC fixes
# ─────────────────────────────────────────────
with open("scratch/run_full_assembly.py", "r", encoding="utf-8") as f:
    asm = f.read()

# 3a. Add 1.2–1.5 entries after "1.1 Project Description"
asm = asm.replace(
    '    ("1.1 Project Description", "1.1 Project Description"),\n    ("Chapter 2: Literature Review", "Chapter 2: Literature Review"),',
    '    ("1.1 Project Description", "1.1 Project Description"),\n    ("1.2 Background", "1.2 Background"),\n    ("1.3 Problem Statement", "1.3 Problem Statement"),\n    ("1.4 Objectives", "1.4 Objectives"),\n    ("1.5 Scope", "1.5 Scope"),\n    ("Chapter 2: Literature Review", "Chapter 2: Literature Review"),'
)

# 3b. Add 6.3 System Screenshots entry after "Implementation"
asm = asm.replace(
    '    ("Implementation", "Implementation"),\n    ("Chapter 7: Software Testing", "Chapter 7: Software Testing"),',
    '    ("Implementation", "Implementation"),\n    ("6.3 System Screenshots", "6.3 System Screenshots & Interface Placeholders"),\n    ("Chapter 7: Software Testing", "Chapter 7: Software Testing"),'
)

# 3c. Split Chapter 9 into two separate TOC entries + Appendix
asm = asm.replace(
    '    ("Chapter 9: Future Enhancements Appendix", "Chapter 9: Future Enhancements Appendix"),',
    '    ("Chapter 9: Future Enhancements", "Chapter 9: Future Enhancements"),\n    ("Appendix", "Appendix"),'
)

with open("scratch/run_full_assembly.py", "w", encoding="utf-8") as f:
    f.write(asm)
print("run_full_assembly.py fixed.")

print("\nAll fixes applied. Run 'python scratch/run_full_assembly.py' to rebuild.")

