"""Complete Chapter Builder for the MCA462N Internship Report."""
import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from scratch.report_primitives import (
    add_body_p, add_bullet_p, add_h1, add_h2, add_h3,
    add_code_block, add_image_figure, add_screenshot_placeholder,
    add_custom_table, set_cell_margins, set_cell_shading, set_table_borders
)

DIAGRAMS_DIR = "scratch/diagrams"

def build_chapter_1(doc):
    # Chapter 1 starts immediately at the beginning of the body section (no extra page break)
    add_h1(doc, "Chapter 1: Introduction")
    
    add_h2(doc, "1.1 Project Description")
    add_body_p(doc, 
        "In modern technical education, Outcome-Based Education (OBE) constitutes the foundational pedagogical paradigm mandated by national and international accreditation bodies, including the National Board of Accreditation (NBA) and the Washington Accord. Under this framework, institutions must demonstrate that course assessments systematically evaluate students' attainment of predefined Course Outcomes (COs) and intellectual maturity across cognitive levels defined by Bloom’s Taxonomy. In the Master of Computer Applications (MCA) programme at RV College of Engineering (RVCE), Bengaluru, examination question papers must be meticulously structured to span the entire prescribed curriculum, aim to ensure fair distribution across five distinct course units, and pitch questions at rigorous cognitive tiers ranging from foundational recall (Level 1) to critical synthesis and evaluation (Level 6).",
        space_after=8
    )
    add_body_p(doc,
        "Traditionally, preparing academic examination papers has been a labor-intensive, manual endeavor executed by course coordinators and faculty examiners. Faculty members must sift through multiple dense textbooks, extract relevant concepts, formulate questions aligned with specific Bloom's action verbs, calibrate mark distributions, ensure curriculum coverage across five units, and manually construct exhaustive model answers with itemized marking schemes. This manual process suffers from several critical vulnerabilities: subjective cognitive bias (often resulting in an over-concentration of low-level recall questions), uneven syllabus representation, lack of standardized marking rubrics, and extensive time investment, representing a significant and recurring commitment of faculty effort.",
        space_after=8
    )
    add_body_p(doc,
        "While cloud-based Large Language Models (LLMs) such as OpenAI's GPT-4 or Anthropic's Claude offer advanced text generation capabilities, their deployment in academic examination setting faces significant operational and privacy barriers. First, institutional examination papers and unreleased assessment materials represent sensitive, high-stakes intellectual property; transmitting unpublished questions or proprietary textbook excerpts to commercial cloud servers introduces serious data privacy and leakage risks. Second, commercial cloud APIs incur recurring financial costs through per-token pricing and monthly enterprise subscription tiers, creating financial burdens that violate institutional zero-cost mandates for state-aided educational environments. Third, external APIs suffer from latency fluctuations, internet outages, and sudden rate limits, preventing deterministic, offline examination generation within secure institutional premises.",
        space_after=8
    )
    add_body_p(doc,
        "To resolve these challenges, this internship project, carried out at RVCE Boston AI Research and Business Solutions (Center of Excellence in AI/ML, RV College of Engineering, Bengaluru), presents the design, implementation, and evaluation of a local, zero-cost Retrieval-Augmented Generation (RAG) Question Paper Generator that runs locally and offline by default. Operating entirely on local workstation hardware without requiring paid APIs or internet connectivity, the system ingests one or more prescribed textbook PDFs, extracts hierarchical chapters and sections, builds a dense local vector index using sentence embeddings (BAAI/bge-small-en-v1.5), and orchestrates a local open-weights language model (Meta Llama 3.1 8B served via Ollama) to synthesize outcome-aligned question papers. The architecture features deficit-based greedy blueprint allocation, multi-textbook unit filtering, verified model answer generation with choice alternative splitting, itemized examiner marking schemes, multi-provider diagram text fallbacks, and automated dual-format export to Microsoft Word (.docx) and Adobe PDF (.pdf) documents.",
        space_after=8
    )

    add_h2(doc, "1.2 Background")
    add_body_p(doc,
        "The cognitive assessment of university students has evolved significantly since Benjamin Bloom introduced the Taxonomy of Educational Objectives in 1956 [1]. Bloom’s original hierarchy classified cognitive behavior into six ascending levels: Knowledge, Comprehension, Application, Analysis, Synthesis, and Evaluation. In 2001, Lorin Anderson and David Krathwohl [2] published a comprehensive revision that transformed the static noun-based taxonomy into a dynamic two-dimensional framework comprising Cognitive Processes (Remember, Understand, Apply, Analyze, Evaluate, Create) and Knowledge Dimensions (Factual, Conceptual, Procedural, Metacognitive).",
        space_after=8
    )
    add_body_p(doc,
        "Concurrently, institutional guidelines for this system require that every course define between 4 and 6 Course Outcomes (the range MIN_COS=4, MAX_COS=6 is an institutional configuration parameter) mapped to overarching Programme Outcomes (POs). Assessment instruments must provide verifiable evidence of outcome attainment. The emergence of Retrieval-Augmented Generation (RAG) by Lewis et al. [3] in 2020 demonstrated that pairing parametric memory (neural language models) with non-parametric retrieval (vectorized knowledge passages) dramatically minimizes factual hallucinations while grounding generation in authentic source corpora. By executing RAG entirely on local consumer-grade computing hardware, educational institutions can enforce rigorous OBE alignment while preserving absolute content confidentiality.",
        space_after=8
    )

    add_h2(doc, "1.3 Problem Statement")
    add_body_p(doc,
        "Academic institutions require an automated, privacy-preserving, and pedagogically sound system capable of generating comprehensive examination question papers directly from prescribed technical textbooks and course syllabi. The system must fulfill the following formal requirements without incurring financial costs or utilizing external cloud services:",
        space_after=6
    )
    add_bullet_p(doc, "Extract clean text, structural heading hierarchies, and multimodal figures from multiple textbook PDFs while removing headers, footers, front matter, and non-content index pages.", bold_prefix="1. Ingestion Integrity: ")
    add_bullet_p(doc, "Map course syllabus topics and textbooks across 5 distinct academic units and score content chunks semantically against 4 to 6 Course Outcomes.", bold_prefix="2. Outcome Alignment: ")
    add_bullet_p(doc, "Generate mathematically balanced examination blueprints under strict academic presets (50 marks compulsory; 100 marks with mirrored internal choice alternatives), respecting teacher-defined Bloom's Taxonomy cognitive bands (L1-L2 30-40%, L3-L4 30-40%, L5-L6 10-20%).", bold_prefix="3. Blueprint Balancing: ")
    add_bullet_p(doc, "Synthesize unambiguous question stems anchored by active Bloom's verbs, complete with verified model answers, itemized examiner marking schemes, and grounded diagram fallbacks.", bold_prefix="4. Grounded Synthesis: ")
    add_bullet_p(doc, "Enforce multi-tier automated validation to eliminate duplicate stems, circular logic, deictic references, and ungrounded statements.", bold_prefix="5. Quality Assurance: ")
    add_bullet_p(doc, "Export publication-quality DOCX and PDF documents featuring fixed table widths, soft token breakpoints to prevent cell overflow, and mandatory institutional headers on all pages.", bold_prefix="6. Layout Safeguards: ")

    add_h2(doc, "1.4 Objectives")
    add_body_p(doc, "The key technical and engineering objectives of this project are:", space_after=6)
    add_bullet_p(doc, "To engineer an offline PDF extraction and hierarchical heading detection pipeline combining Table of Contents (TOC) metadata and font-size statistical heuristics.", bold_prefix="Objective 1 (Document Ingestion): ")
    add_bullet_p(doc, "To develop a local dense vector indexing subsystem utilizing the BAAI/bge-small-en-v1.5 embedding model to compute cosine similarity scores between textbook chunks and Course Outcomes.", bold_prefix="Objective 2 (Semantic Retrieval): ")
    add_bullet_p(doc, "To implement a deficit-based greedy allocation algorithm capable of building balanced examination blueprints for 50-mark and 100-mark configurations.", bold_prefix="Objective 3 (Blueprint Engine): ")
    add_bullet_p(doc, "To deploy a local LLM inference harness leveraging Ollama with Meta Llama 3.1 8B, incorporating strict concurrency clamping (1 worker on 4GB VRAM) and streaming inactivity timeouts.", bold_prefix="Objective 4 (Local Generation): ")
    add_bullet_p(doc, "To generate examiner marking schemes that itemize criteria points summing exactly to total question marks, backed by a multi-provider grounded text fallback for diagram questions.", bold_prefix="Objective 5 (Rubrics & Fallback): ")
    add_bullet_p(doc, "To construct an interactive Streamlit web dashboard enabling faculty to upload syllabi, inspect unit-to-book mappings, customize weightages, and download formatted papers.", bold_prefix="Objective 6 (User Experience): ")
    add_bullet_p(doc, "To establish an automated test suite that runs offline, verifying blueprint balancing, generation retries, diagram fallback resilience, and bounding-box margin containment.", bold_prefix="Objective 7 (Verification & Testing): ")

    add_h2(doc, "1.5 Scope")
    add_body_p(doc,
        "The operational scope of the project encompasses undergraduate and postgraduate academic curricula within autonomous and affiliated engineering institutions, with primary customization for the MCA programme at RV College of Engineering. The system operates on standard faculty computing hardware (including laptops equipped with 4GB VRAM consumer GPUs such as NVIDIA GeForce RTX 3050, or modern multi-core x86-64 CPUs with 16GB system RAM). It supports single or multi-textbook PDF ingestion, autonomous VTU 5-unit syllabus structures, 50-mark and 100-mark examination presets, and offline paper delivery. The project deliberately excludes commercial cloud APIs from its core generation pipeline to honor institutional zero-cost and data confidentiality mandates (running locally and offline by default).",
        space_after=8
    )

def build_chapter_2(doc):
    add_h1(doc, "Chapter 2: Literature Review")
    
    add_h2(doc, "2.1 Literature Survey")
    add_body_p(doc,
        "The automated generation of academic assessment items has been a subject of extensive inquiry across computer science and pedagogical research. Traditional automated question generation (AQG) systems relied predominantly on rule-based syntactic transformations and template filling. Mitkov et al. [4] demonstrated semantic-relation approaches to extract multiple-choice question stems from electronic textbooks, but noted severe limitations in syntactic flexibility and higher-order reasoning. With the advent of deep learning, sequence-to-sequence neural architectures and transformer-based pretrained models [5] revolutionized natural language generation.",
        space_after=8
    )
    add_body_p(doc,
        "In 2020, Lewis et al. [3] introduced Retrieval-Augmented Generation (RAG), combining a pretrained dense retriever with a sequence-to-sequence generator. RAG allows language models to dynamically query non-parametric knowledge repositories (such as vectorized document collections), achieving state-of-the-art performance on knowledge-intensive benchmarks while mitigating hallucinations. Reimers and Gurevych [6] introduced Sentence-BERT (SBERT), demonstrating that Siamese and triplet network structures drastically accelerate semantic similarity comparisons by deriving semantically meaningful sentence embeddings in low-dimensional vector space. Xiao et al. [7] advanced dense representation learning with the BAAI General Embedding (BGE) family, showing that BAAI/bge-small-en-v1.5 achieves exceptional retrieval accuracy and ranking performance across diverse English academic corpora while maintaining a compact parameter footprint (33M parameters) suitable for local CPU and consumer GPU inference.",
        space_after=8
    )
    add_body_p(doc,
        "The release of Meta AI’s open-weights foundation models, culminating in Llama 3 and Llama 3.1 [8], demonstrated that highly quantized 8-billion parameter models (such as llama3.1:8b quantized to 4-bit GGUF) match or exceed previous generation 70B parameter models in instruction following, factual reasoning, and contextual synthesis. The Ollama project [9] provided a high-performance local serving runtime utilizing llama.cpp, enabling local HTTP inference with unified KV-cache management, Flash Attention, and memory quantization. Simultaneously, educational assessment frameworks formalized the requirement that university examinations must align with revised Bloom's Taxonomy levels [1, 2], establishing clear cognitive thresholds across engineering curricula.",
        space_after=8
    )

    add_h2(doc, "2.2 Existing and Proposed System")
    add_body_p(doc,
        "A rigorous comparative analysis between traditional manual question setting, commercial cloud-based AI wrappers, legacy rule-based tools, and the proposed Local RAG system highlights the distinctive operational and architectural advantages of the implemented approach, as detailed in Table 2.1.",
        space_after=8
    )
    
    headers_t21 = ["System Dimension", "Manual Setting", "Commercial Cloud AI", "Legacy Template Systems", "Proposed Local RAG System"]
    data_t21 = [
        ["Financial Cost", "Zero software cost (High faculty labor cost)", "Recurring cost (per-token pricing varies by provider and model tier)", "Zero software cost (High template setup cost)", "Zero Cost (Free open-source tools & compute)"],
        ["Data Privacy", "Complete privacy (Confidential inside dept.)", "Severe risk (Data sent to commercial servers)", "Complete privacy (Local machine execution)", "Local by default (no external calls with the default Ollama provider)"],
        ["Hardware Needs", "Standard office desktop", "Any web browser (Cloud execution)", "Standard office desktop", "Consumer Laptop / GPU (4GB VRAM or multi-core CPU)"],
        ["Cognitive Control", "Subjective; heavily biased toward L1-L2", "Prompt-dependent; erratic verb calibration", "Rigid; restricted to fill-in-the-blank / MCQs", "Strict Bloom's verb enforcement (L1 to L6)"],
        ["Syllabus Grounding", "Manual page searching across books", "Prone to external hallucinations / drift", "Brittle exact keyword matches", "Dense semantic RAG grounded in textbook chunks"],
        ["Exam Presets", "Manual math and mark allocation", "Uncontrolled question mark distribution", "Static templates only", "Deficit-based greedy allocation (50M & 100M)"],
        ["Marking Schemes", "Manually written; often subjective", "Generic paragraphs without point splits", "Not supported / static answers", "Itemized checkable criteria summing to marks"],
        ["Diagram Fallback", "Hand-drawn sketches / photocopies", "No fallback / hallucinated visual text", "None", "Multi-provider grounded text fallback guidance"],
        ["Export Safeguards", "Manual Word formatting; tedious", "Plain markdown or raw unformatted text", "Fixed plain text format", "DOCX & PDF with anti-overflow & headers"],
    ]
    add_custom_table(doc, "2.1", "Comparison of Existing Question Paper Generation Systems vs. Proposed System", headers_t21, data_t21, [1.3, 1.3, 1.3, 1.3, 1.3])

    add_h2(doc, "2.3 Tools and Technologies used")
    add_body_p(doc,
        "The technical stack chosen for the project consists entirely of enterprise-grade, permissive open-source libraries and frameworks [6, 7, 8, 9, 10, 11], summarized in Table 2.2.",
        space_after=8
    )
    headers_t22 = ["Technology / Tool", "Version", "Role / Subsystem", "Technical Justification & Purpose"]
    data_t22 = [
        ["Python", "3.12.3", "Core Language", "High-performance runtime, modern typing, asynchronous process management"],
        ["PyMuPDF (fitz)", "1.26.x", "Ingestion & Validation", "Ultra-fast PDF text extraction, font metadata parsing, image extraction, and bbox inspection"],
        ["SentenceTransformers", "3.x", "Dense Embedding Engine", "Local execution of state-of-the-art transformer embedding models with batch optimization"],
        ["BAAI/bge-small-en-v1.5", "1.5", "Semantic Vector Model", "33M parameter dense model yielding 384-dimensional embeddings for CO and chunk similarity"],
        ["Ollama Runtime", "0.3.x+", "Local LLM Serving", "Local REST daemon managing GGUF quantization, GPU layer offloading, and KV-cache"],
        ["Meta Llama 3.1 8B", "8B (q4_0)", "Inference Model", "High-accuracy instruction-tuned open weights foundation model with 128k context support"],
        ["Streamlit", "1.38.x+", "Web User Interface", "Reactive Python-native web application for interactive multi-step teacher workflows"],
        ["python-docx", "1.1.2", "Word Document Engine", "OOXML document construction with customized cell borders, shading, and table layouts"],
        ["ReportLab", "4.2.x", "PDF Generation Engine", "High-fidelity programmatic PDF publishing utilizing Flowable Paragraphs, Tables, and Canvases"],
        ["pytest", "9.2.0", "Test Automation", "Comprehensive testing harness executing 259 automated unit, integration, and regression tests"],
    ]
    add_custom_table(doc, "2.2", "Tools and Technologies Used in the Implementation", headers_t22, data_t22, [1.4, 0.8, 1.5, 2.8])

    add_h2(doc, "2.4 Hardware and Software Requirements")
    add_body_p(doc,
        "The system has been engineered to operate efficiently across both standard faculty laptops and high-performance laboratory workstations. Table 2.3 and Table 2.4 detail the physical hardware specifications and operating environment requirements.",
        space_after=8
    )
    headers_t23 = ["Hardware Component", "Minimum Requirement", "Recommended Specification"]
    data_t23 = [
        ["Processor (CPU)", "Intel Core i5 (8th Gen) or AMD Ryzen 5 (4 cores, 8 threads)", "Intel Core i7/i9 (12th Gen+) or AMD Ryzen 7/9 (8+ cores, 16 threads)"],
        ["System Memory (RAM)", "16 GB DDR4 RAM", "32 GB DDR4/DDR5 RAM"],
        ["Graphics Processing Unit (GPU)", "NVIDIA GeForce RTX 3050 Laptop GPU (4 GB VRAM)", "NVIDIA RTX 3060 / 4060 / A4000 (8 GB to 16 GB VRAM)"],
        ["Storage Space", "10 GB available SSD space (Model weights + cache)", "25 GB available NVMe M.2 High-Speed SSD"],
        ["Network Interface", "Offline operation (Internet needed only during initial setup)", "Offline operation; local gigabit loopback interface (127.0.0.1)"],
    ]
    add_custom_table(doc, "2.3", "Minimum and Recommended Hardware Requirements", headers_t23, data_t23, [1.6, 2.4, 2.5])

    headers_t24 = ["Software Component", "Specification / Version", "Operational Purpose"]
    data_t24 = [
        ["Operating System", "Ubuntu Linux 22.04 / 24.04 LTS, Debian 12, or Windows 11 (64-bit)", "Host operating system for Ollama daemon and Python runtime"],
        ["Python Runtime", "Python 3.12 64-bit Virtual Environment (.venv)", "Isolated environment containing all dependency packages"],
        ["NVIDIA CUDA Toolkit", "CUDA 12.1+ / cuDNN 8.9+ (Optional for GPU acceleration)", "Hardware acceleration for Ollama GGUF layer offloading and PyTorch"],
        ["Ollama Daemon", "Ollama Linux / Windows native binary listening on 11434", "Local inference engine hosting llama3.1:8b"],
        ["Document Viewer Tools", "LibreOffice 24.x+ / MS Word and Adobe Acrobat Reader", "Verification of exported .docx and .pdf examination papers"],
    ]
    add_custom_table(doc, "2.4", "Software Environment and Dependency Specifications", headers_t24, data_t24, [1.6, 2.4, 2.5])

def build_chapter_3(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 3: Software Requirement Specifications")
    
    add_h2(doc, "3.1 Introduction")
    add_body_p(doc,
        "The Software Requirement Specification (SRS) establishes the complete functional and non-functional requirements governing the Local RAG Question Paper Generator. This document delineates product features, external interfaces, performance thresholds, operational design constraints, and pedagogical standards, serving as the definitive baseline for system design, implementation, and quality verification.",
        space_after=8
    )

    add_h2(doc, "3.2 General Description")
    add_body_p(doc,
        "The system is a self-contained, offline desktop-and-web software solution engineered for faculty members, course coordinators, and academic examination boards. It interfaces with locally stored course syllabi and digital textbook PDF files. The operational lifecycle proceeds across five staged phases: (1) Ingestion and structural preprocessing of textbook PDFs; (2) Semantic topic-to-chapter mapping and vector embedding; (3) Deficit-based blueprint generation; (4) Local LLM question, model answer, and marking scheme synthesis; and (5) Document validation and multi-format publication.",
        space_after=8
    )

    add_h2(doc, "3.3 Functional Requirement")
    add_body_p(doc,
        "The functional capabilities of the software are cataloged in Table 3.1, detailing system inputs, internal processing algorithms, and verified outputs.",
        space_after=8
    )
    headers_t31 = ["Req ID", "Requirement Name", "Description & Processing Logic", "Expected System Output"]
    data_t31 = [
        ["FR-01", "Multi-Book PDF Ingestion", "Ingest single or multiple textbook PDFs, strip running headers/footers, and parse font sizes.", "Normalized plain text stream with page metadata."],
        ["FR-02", "TOC Heading Detection", "Detect chapters and sections using TOC metadata fallback to font-size heuristics.", "Hierarchical document outline (Book > Chapter > Section)."],
        ["FR-03", "Section-Aware Chunking", "Partition text into overlapping sliding-window chunks (MAX_WORDS=350, OVERLAP=40).", "Indexed chunks JSON schema with chunk_id and word counts."],
        ["FR-04", "Course Outcome Mapping", "Compute 384-d embeddings using BGE-small and calculate cosine similarity against COs.", "CO score mapping matrix attached to each chunk."],
        ["FR-05", "Deficit Greedy Blueprinting", "Allocate exam slots to minimize deficit against target BT and CO percentage distributions.", "Balanced blueprint slot list with unit, CO, BT, and marks."],
        ["FR-06", "Academic Presets", "Support 50-mark standard and 100-mark choice presets with mirrored alternative groups.", "Validated question plan enforcing identical marks per unit."],
        ["FR-07", "Bloom's Verb Prompting", "Sample specific action verbs per cognitive level (L1-L6) and inject into generation prompts.", "Unambiguous question stem starting with target action verb."],
        ["FR-08", "Model Answer Synthesis", "Generate comprehensive answers grounded in source chunks; split choice alternatives with OR.", "Primary model answer and answer_alternatives list."],
        ["FR-09", "Examiner Marking Scheme", "Synthesize itemized criteria with marks, expected points, and pedagogical reasons.", "Valid MarkingScheme dict summing exactly to question marks."],
        ["FR-10", "Diagram Text Fallback", "Detect figure usability via fitz; generate grounded text fallback if figure missing/corrupt.", "Examiner diagram guidance inserted into marking scheme."],
        ["FR-11", "Pedagogical Validation", "Verify verb compliance, cosine similarity (<0.85), deictic ban, and grounding ratio (<0.35).", "Pass/retry flag with diagnostic validation failure reason."],
        ["FR-12", "Cumulative Totals Engine", "Compute achieved marks and percentage totals per CO and BT band across choice options.", "Totals summary table and target deviation report."],
        ["FR-13", "Dual-Format Document Export", "Generate academic DOCX and PDF documents with anti-overflow wrapping and center headers.", "Formatted student and faculty .docx and .pdf files."],
        ["FR-14", "Deterministic Mock Mode", "Provide offline MockClient executing synthetic generation without running Ollama daemon.", "Deterministic test fixtures and reproducible offline demos."],
    ]
    add_custom_table(doc, "3.1", "Functional Requirements Specification", headers_t31, data_t31, [0.8, 1.4, 2.6, 1.7])

    add_h2(doc, "3.4 External Interfaces Requirements")
    add_body_p(doc, "The system interfaces with multiple external entities, categorized as follows:", space_after=6)
    add_bullet_p(doc, "A multi-tab Streamlit dashboard providing intuitive file drag-and-drop, interactive chapter selection dropdowns, dynamic outcome weightage sliders, and inline question/scheme review editors.", bold_prefix="User Interface (UI): ")
    add_bullet_p(doc, "Local CPU multi-threading and optional NVIDIA CUDA GPU acceleration interfacing directly with Ollama's GGUF runtime.", bold_prefix="Hardware Interface: ")
    add_bullet_p(doc, "Local loopback REST API communicating with Ollama on http://localhost:11434, and direct OS file system I/O managing disk caches under .cache/ingestion and .cache/generation.", bold_prefix="Software Interface: ")
    add_bullet_p(doc, "Default operation uses strict local loopback IPC (127.0.0.1) with no external internet communication. Optional diagram fallback providers (openai, gemini) exist but are disabled by default and require explicit API key configuration.", bold_prefix="Communication Interface: ")

    add_h2(doc, "3.5 Non Functional Requirements")
    add_body_p(doc,
        "System quality attributes, performance constraints, and reliability metrics are codified in Table 3.2.",
        space_after=8
    )
    headers_t32 = ["NFR ID", "Quality Dimension", "Requirement Specification & Quantitative Target", "Validation Mechanism"]
    data_t32 = [
        ["NFR-01", "Zero API Cost", "System must never require paid cloud API keys, subscriptions, or credit card billing.", "Code audit; test suite runs without network access"],
        ["NFR-02", "Data Confidentiality", "Unpublished assessment material and textbook excerpts must never leave local machine.", "Default Ollama provider makes no external network calls; optional cloud providers (OpenAI, Gemini) are disabled by default and require explicit configuration."],
        ["NFR-03", "Generation Safety", "Ollama inference worker clamped to 1 on 4GB VRAM to prevent system crashes.", "OLLAMA_NUM_PARALLEL clamp enforced in config.py."],
        ["NFR-04", "Stream Timeout", "Streaming token generation must abort and retry if no token arrives within 60s.", "OLLAMA_INACTIVITY_TIMEOUT streaming watchdog."],
        ["NFR-05", "Layout Robustness", "Exported DOCX and PDF documents must exhibit zero text overflow beyond margins.", "PyMuPDF text span bounding-box margin test verification."],
        ["NFR-06", "Determinism", "System must support random seeds for fully reproducible blueprint allocation.", "Pytest test_determinism_with_seed passing."],
        ["NFR-07", "Non-Interruption", "Diagram fallback generation failure must never abort overall paper export.", "Exception suppression returning baseline hand-drawn guidance."],
    ]
    add_custom_table(doc, "3.2", "Non-Functional Requirements Specification", headers_t32, data_t32, [0.8, 1.4, 2.6, 1.7])

    add_h2(doc, "3.6 Design Constraints")
    add_body_p(doc,
        "The project architecture adheres to the following explicit design constraints:",
        space_after=6
    )
    add_bullet_p(doc, "The entire pipeline must run without internet access once dependencies and model weights are cached.", bold_prefix="1. Zero External Compute: ")
    add_bullet_p(doc, "Model residency and KV-cache must not exceed 4 GB VRAM, preventing out-of-memory kernel panics on laptop GPUs.", bold_prefix="2. 4GB VRAM Ceiling: ")
    add_bullet_p(doc, "In accordance with institutional guidelines, examination papers must define at least 4 and at most 6 Course Outcomes (MIN_COS=4, MAX_COS=6).", bold_prefix="3. Outcome Cardinality: ")
    add_bullet_p(doc, "Total marks for each unit must be identical across internal choice alternatives (OR branches), ensuring parity in difficulty.", bold_prefix="4. Mirror Property: ")

    add_h2(doc, "3.7 Other Requirements (If applicable)")
    add_body_p(doc,
        "Table 3.3 catalogs the cognitive levels of Bloom’s Revised Taxonomy, their associated cognitive bands, default weight distributions, and exemplar action verbs codified in blooms/verb_bank.py.",
        space_after=8
    )
    headers_t33 = ["Bloom's Level", "Band", "Default %", "Teacher Range", "Cognitive Description", "Exemplar Action Verbs"]
    data_t33 = [
        ["L1: Remember", "L1-L2", "20%", "30% - 40% (Combined L1-L2)", "Recall facts, definitions, basic concepts", "Define, List, State, Name, Recall, Identify, Mention"],
        ["L2: Understand", "L1-L2", "20%", "30% - 40% (Combined L1-L2)", "Explain ideas, interpret concepts, summarize", "Explain, Describe, Illustrate, Summarize, Classify, Interpret"],
        ["L3: Apply", "L3-L4", "20%", "30% - 40% (Combined L3-L4)", "Use information in new situations, solve", "Calculate, Solve, Demonstrate, Apply, Implement, Compute"],
        ["L4: Analyze", "L3-L4", "20%", "30% - 40% (Combined L3-L4)", "Distinguish parts, analyze relationships", "Compare, Contrast, Analyze, Differentiate, Categorize, Examine"],
        ["L5: Evaluate", "L5-L6", "10%", "10% - 20% (Combined L5-L6)", "Justify a decision, critique, appraise", "Evaluate, Justify, Critique, Appraise, Defend, Assess"],
        ["L6: Create", "L5-L6", "10%", "10% - 20% (Combined L5-L6)", "Formulate new ideas, design solutions", "Design, Formulate, Construct, Devise, Synthesize, Propose"],
    ]
    add_custom_table(doc, "3.3", "Bloom's Taxonomy Cognitive Levels and Action Verb Distribution", headers_t33, data_t33, [1.0, 0.7, 0.8, 1.4, 1.4, 1.2])

def build_chapter_4(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 4: System Design")
    
    add_h2(doc, "4.1 System Perspective / Architectural Design")
    add_body_p(doc,
        "The system follows a modular, five-tier layered architecture designed for maximum decoupling, robust testability, and deterministic offline execution. Each layer communicates through strongly typed data contracts defined in contracts.py. Figure 4.1 illustrates the high-level architecture of the system.",
        space_after=8
    )
    
    fig_41_path = os.path.join(DIAGRAMS_DIR, "fig_4_1_architecture.png")
    if os.path.exists(fig_41_path):
        add_image_figure(doc, fig_41_path, "4.1", "High-Level System Architecture of Local RAG Question Paper Generator", width_inches=6.3)
        
    add_body_p(doc,
        "The five architectural layers function as follows:",
        space_after=6
    )
    add_bullet_p(doc, "Constructed with Streamlit, this layer handles user interactions, file uploads (PDF textbooks and syllabi), unit-to-chapter source mapping, interactive blueprint parameter tuning, live question editing, and one-click document exports.", bold_prefix="1. Presentation & Interaction Layer: ")
    add_bullet_p(doc, "Contains the blueprint engine (build_blueprint), paper preset structures (50-mark standard, 100-mark choice), deficit-based greedy allocator, and cumulative totals calculator. It coordinates multi-unit constraints and enforces Bloom's and CO weight fulfillment.", bold_prefix="2. Application Orchestration Layer: ")
    add_bullet_p(doc, "Implements PyMuPDF-based text and font parsing, TOC-first heading detection, section-wise sliding window chunking, multimodal figure extraction, and dense sentence embedding via BAAI/bge-small-en-v1.5 to score chunks semantically against Course Outcomes.", bold_prefix="3. Ingestion & Retrieval Subsystem: ")
    add_bullet_p(doc, "Drives the generation of questions, model answers, itemized marking schemes, and diagram text fallbacks using the local Ollama LLM runtime (Meta Llama 3.1 8B) or the deterministic MockClient. It enforces multi-tier quality checks including Bloom's verb verification, cosine similarity duplicate detection (< 0.85), and answer sentence grounding verification.", bold_prefix="4. Generation & Pedagogical Validation Core: ")
    add_bullet_p(doc, "Manages disk caches (.cache/ingestion and .cache/generation), figure assets, and high-fidelity document generation using PyMuPDF [10] for ingestion, python-docx for Word, and ReportLab [11] for PDF, incorporating anti-overflow word wrapping, soft breakpoints, and mandatory institutional headers.", bold_prefix="5. Persistence & Document Export Engine: ")

    add_h2(doc, "4.2 Context Diagram")
    add_body_p(doc,
        "The context diagram (Data Flow Diagram Level 0) models the boundary of the Local RAG Question Paper Generator and its interactions with external human and computational entities. As illustrated in Figure 4.2, the system acts as an isolated operational boundary within the faculty workstation.",
        space_after=8
    )
    
    fig_42_path = os.path.join(DIAGRAMS_DIR, "fig_4_2_context_diagram.png")
    if os.path.exists(fig_42_path):
        add_image_figure(doc, fig_42_path, "4.2", "Context Diagram (DFD Level 0) of the Exam Generation Platform", width_inches=6.0)

    add_body_p(doc,
        "As depicted in Figure 4.2, the primary human actor is the Faculty Examiner / Question Setter, who inputs PDF textbooks, syllabus outlines, target mark presets (50 or 100 marks), and desired Course Outcome and Bloom’s Taxonomy weights. In return, the system supplies the fully generated question paper, verified model answers, itemized marking schemes, and downloadable Word/PDF artifacts. The local Ollama LLM service acts as a co-located computational entity invoked via local loopback REST calls, receiving grounded context passages and prompt instructions, and returning raw synthesized text. Local storage maintains SHA-256 chunk caches and extracted figure repositories, ensuring complete data containment within the host machine.",
        space_after=8
    )

print("Chapters 1 to 4 built successfully")
