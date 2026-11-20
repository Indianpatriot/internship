"""Second half of the Chapter Builder for MCA462N Internship Report."""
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

def build_chapter_5(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 5: Detailed Design")
    
    add_h2(doc, "5.1 System Design")
    add_body_p(doc,
        "The internal data flow and operational transformations of the Local RAG Question Paper Generator are captured by the Level 1 Data Flow Diagram (DFD) shown in Figure 5.1. The diagram details seven sequential processes and three persistent data stores that govern the pipeline.",
        space_after=8
    )
    
    fig_51_path = os.path.join(DIAGRAMS_DIR, "fig_5_1_dfd_level1.png")
    if os.path.exists(fig_51_path):
        add_image_figure(doc, fig_51_path, "5.1", "Level 1 Data Flow Diagram (DFD) of Ingestion, Retrieval, Generation, and Export", width_inches=6.3)
        
    add_body_p(doc,
        "The seven processes depicted in Figure 5.1 operate in coordinated sequence:",
        space_after=6
    )
    add_bullet_p(doc, "Extracts raw text, font spans, and image bounding boxes from textbook PDFs using PyMuPDF, eliminates running headers/footers, detects structural chapter and section boundaries, and partitions text into overlapping sliding-window chunks (stored in Data Store D1: Textbook Chunks & Figure Repository).", bold_prefix="Process 1.0 (PDF Ingestion & Structure Parsing): ")
    add_bullet_p(doc, "Encodes chunk text passages into 384-dimensional dense vectors using BAAI/bge-small-en-v1.5 and computes cosine similarity scores against faculty-defined Course Outcomes, appending outcome relevance vectors to Data Store D1.", bold_prefix="Process 2.0 (Semantic Embedding & CO Scoring): ")
    add_bullet_p(doc, "Executes a deficit-based greedy allocation algorithm across academic presets (50M / 100M choice), calculating cumulative deficit scores to assign target unit, Bloom's cognitive level, Course Outcome, and marks to each slot (stored in Data Store D2: Blueprint Slots & Target Weights).", bold_prefix="Process 3.0 (Deficit-Based Blueprint Greedy Allocation): ")
    add_bullet_p(doc, "Retrieves candidate text chunks matching the teacher-mapped textbook and chapter for the specific unit, ranking passages by semantic CO relevance to construct concise LLM prompt context.", bold_prefix="Process 4.0 (Passage Retrieval & Context Assembly): ")
    add_bullet_p(doc, "Synthesizes question stems using Bloom's action verbs, crafts detailed model answers with OR alternative splitting, generates itemized marking schemes, and triggers diagram text fallbacks when figures are absent.", bold_prefix="Process 5.0 (Question, Answer & Scheme Generation): ")
    add_bullet_p(doc, "Validates synthesized records against Bloom's verb rules, cosine duplicate threshold (< 0.85), deictic reference bans, and sentence grounding ratios (< 0.35 ungrounded). In case of failure, it triggers targeted LLM retries (up to MAX_SLOT_CALL_BUDGET=6) before storing valid records in Data Store D3: Validated Questions & Schemes.", bold_prefix="Process 6.0 (Multi-Tier Quality Validation & Retry): ")
    add_bullet_p(doc, "Renders validated question paper records and cumulative totals into academic DOCX and PDF documents with anti-overflow protections and center headers.", bold_prefix="Process 7.0 (Dual-Format Document Export): ")

    add_h2(doc, "5.2 Detailed design")
    add_body_p(doc,
        "The detailed engineering design encompasses the sequence of system execution, module interactions, and underlying data contract schemas.",
        space_after=6
    )
    
    add_h3(doc, "5.2.1 End-to-End Generation and Validation Workflow")
    add_body_p(doc,
        "Figure 5.2 illustrates the end-to-end execution sequence across system components during paper generation, including retrieval, prompt construction, LLM streaming, validation, retry loops, and document compilation.",
        space_after=8
    )
    fig_52_path = os.path.join(DIAGRAMS_DIR, "fig_5_2_sequence_diagram.png")
    if os.path.exists(fig_52_path):
        add_image_figure(doc, fig_52_path, "5.2", "End-to-End Generation and Validation Workflow", width_inches=6.1)

    add_h3(doc, "5.2.2 Module Interaction and Package Architecture")
    add_body_p(doc,
        "The modular organization of the codebase and dependencies between packages are depicted in Figure 5.3. The system architecture enforces a clean separation of concerns, anchored by shared data contracts in contracts.py.",
        space_after=8
    )
    fig_53_path = os.path.join(DIAGRAMS_DIR, "fig_5_3_module_interaction.png")
    if os.path.exists(fig_53_path):
        add_image_figure(doc, fig_53_path, "5.3", "Module Interaction and Package Architecture Diagram", width_inches=6.1)

    add_h3(doc, "5.2.3 Core Data Models and Schema Design")
    add_body_p(doc,
        "Figure 5.4 details the entity-relationship architecture and schema hierarchies governing the internal data structures, including PaperPreset, Slot, QuestionRecord, MarkingScheme, SchemeCriterion, and Figure.",
        space_after=8
    )
    fig_54a_path = os.path.join(DIAGRAMS_DIR, "fig_5_4a_blueprint_models.png")
    if os.path.exists(fig_54a_path):
        add_image_figure(doc, fig_54a_path, "5.4a", "Core Data Models - Blueprint and Planning Entities", width_inches=6.1)

    fig_54b_path = os.path.join(DIAGRAMS_DIR, "fig_5_4b_record_models.png")
    if os.path.exists(fig_54b_path):
        add_image_figure(doc, fig_54b_path, "5.4b", "Core Data Models - Question, Rubric and Multimodal Asset Entities", width_inches=6.2)

    add_h3(doc, "5.2.4 Revised Bloom's Two-Dimensional Taxonomy Matrix")
    add_body_p(doc,
        "The system incorporates Anderson and Krathwohl's [2] Revised Bloom's Taxonomy, modeling both Cognitive Process Dimensions (L1-L6) and Knowledge Dimensions (Factual, Conceptual, Procedural, Metacognitive). Table 5.1 illustrates the 2D taxonomy matrix structure codified in blooms/revised_taxonomy.py.",
        space_after=8
    )
    headers_t51 = ["Knowledge Dimension", "L1: Remember", "L2: Understand", "L3: Apply", "L4: Analyze", "L5: Evaluate", "L6: Create"]
    data_t51 = [
        ["Factual Knowledge", "Recall terminology, list specific facts", "Summarize properties, classify terms", "Apply formulas, use facts in direct tasks", "Distinguish factual differences", "Critique factual accuracy", "Devise factual taxonomies"],
        ["Conceptual Knowledge", "Recognize categories, state principles", "Explain theories, models, structures", "Use conceptual models in unfamiliar cases", "Differentiate component interactions", "Assess theoretical consistency", "Construct new conceptual models"],
        ["Procedural Knowledge", "Recall algorithms, state step sequence", "Describe execution flow, clarify steps", "Execute algorithms, implement code", "Analyze algorithmic complexity, debug", "Critique procedural efficiency", "Formulate novel algorithmic designs"],
        ["Metacognitive Knowledge", "Identify cognitive strategies", "Explain personal learning methods", "Apply heuristic reflection", "Deconstruct strategic reasoning", "Evaluate cognitive trade-offs", "Create adaptive heuristic frameworks"],
    ]
    add_custom_table(doc, "5.1", "Revised Bloom's Two-Dimensional Taxonomy Matrix Structure", headers_t51, data_t51, [1.4, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85])

    add_h3(doc, "5.2.5 Data Contract Specifications")
    add_body_p(doc,
        "Table 5.2 documents the primary fields, data types, and operational semantics of the core contracts defined in contracts.py.",
        space_after=8
    )
    headers_t52 = ["Contract Name", "Key Fields & Types", "Validation Rules & Semantic Purpose"]
    data_t52 = [
        ["Slot", "unit: int, question_no: int, sub_index: int|str, co: str, level: str, marks: int, alternative_group: Optional[str], kd: str", "Defines single blueprint slot. level in L1-L6; marks > 0; alternative_group mirrors choice pairs."],
        ["QuestionRecord", "id: str, question: str, answer: str, answer_alternatives: list[str], level: str, co: str, marks: int, book_id: str, chapter: str, valid: bool, marking_scheme: MarkingScheme", "Complete generated question record. question ends with '?'; valid=True indicates pass; marking_scheme matches marks."],
        ["MarkingScheme", "total_marks: int|float, criteria: list[SchemeCriterion], notes: Optional[str], is_fallback: bool, diagram_fallback: Optional[str]", "Examiner checkable criteria rubric. criteria marks sum exactly to total_marks; is_fallback indicates rule-based fallback."],
        ["SchemeCriterion", "no: int, criterion: str, expected: str, marks: int|float, kind: str, reason: str, partial_credit: Optional[str], diagram_fallback: Optional[str]", "Single checkable point. kind in {definition, diagram, steps...}; reason provides pedagogical justification."],
        ["Figure", "figure_id: str, book_id: str, page: int, bbox: tuple[float, 4], image_path: str, caption: str, kind: str, width: int, height: int", "Extracted textbook figure. Checked for file existence and non-zero size via fitz.Pixmap."],
        ["Weights", "bt: dict[str, float], co: dict[str, float]", "Target fractions. bt and co fractions must each sum to 1.0; bt warns if outside TEACHER_BT_RANGES."],
    ]
    add_custom_table(doc, "5.2", "Core Data Contract Fields and Schemas", headers_t52, data_t52, [1.3, 2.5, 2.7])

def build_chapter_6(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 6 Implementation")
    
    add_h2(doc, "6.1 Code Snippets / PDL")
    add_body_p(doc,
        "This section presents simplified excerpts from core algorithmic implementations in the production repository, illustrating key patterns in the greedy blueprint allocator, unit source filtering, generation retry loop, marking scheme validation, diagram fallback logic, and anti-overflow document layout mechanisms. The snippets omit imports, logging, and error-handling present in the production code.",
        space_after=8
    )
    
    # Snippet 1
    code_s1 = """def build_blueprint(preset=100, sub_question_counts=2, bt_weights=None, co_weights=None, seed=None):
    # 1. Initialize deficit tracking for Bloom's bands and Course Outcomes
    bt_target = {band: weight * total_marks for band, weight in bt_weights.items()}
    co_target = {co: weight * total_marks for co, weight in co_weights.items()}
    allocated_slots = []
    
    # 2. Iterate through units and mirrored choice question pairs
    for unit in range(1, units + 1):
        for q_idx in range(questions_per_unit):
            group_id = f"U{unit}" if is_choice else None
            # Compute current deficits: target_marks - assigned_marks
            candidate_band = max(bt_target, key=lambda b: bt_target[b] - current_bt[b])
            candidate_co = max(co_target, key=lambda c: co_target[c] - current_co[c])
            
            # Sub-question marks allocation (e.g. 20 -> [10, 10])
            sub_marks = _split_marks(question_marks, sub_question_counts)
            for s_idx, m in enumerate(sub_marks):
                level = sample_level_from_band(candidate_band, rng)
                slot = Slot(unit=unit, question_no=q_num, sub_index=s_idx+1,
                            co=candidate_co, level=level, marks=m, alternative_group=group_id)
                allocated_slots.append(slot)
    return {"slots": allocated_slots, "report": calculate_blueprint_stats(allocated_slots)}"""
    add_code_block(doc, code_s1, "Snippet 6.1: Deficit-Based Greedy Blueprint Allocation Algorithm (blueprint.py)")

    # Snippet 2
    code_s2 = """def select_chunks_for_unit(chunks: list[dict], unit_sources: dict, unit: int) -> list[dict]:
    # Multi-textbook unit filtering: selects chunks matching mapped book and chapters
    target_mapping = unit_sources.get(unit) or unit_sources.get(str(unit))
    if not target_mapping:
        return chunks  # fallback to all chunks if unmapped
        
    filtered = []
    for chunk in chunks:
        book = chunk.get("book_id") or chunk.get("source")
        chap = chunk.get("chapter")
        if book in target_mapping:
            allowed_chaps = target_mapping[book]
            if not allowed_chaps or chap in allowed_chaps:
                filtered.append(chunk)
    return filtered"""
    add_code_block(doc, code_s2, "Snippet 6.2: Multi-Textbook Unit Source Chunk Filtering (retrieval/sources.py)")

    # Snippet 3
    code_s3 = """# Note: excerpted and simplified; full implementation in generation/generator.py
def generate_paper_by_slots(chunks, blueprint, unit_sources, outcomes, client):
    questions = []
    for slot in blueprint["slots"]:
        unit_chunks = select_chunks_for_unit(chunks, unit_sources, slot["unit"])
        slot_success = False
        
        for attempt in range(MAX_SLOT_CALL_BUDGET):
            chunk = sample_top_co_chunk(unit_chunks, slot["co"])
            prompt = build_question_prompt(chunk["text"], slot["level"], slot["marks"], slot["kd"])
            raw_q = client.generate(prompt)
            
            # Multi-tier quality validation
            ok, reason = validate_question(raw_q, slot["level"], chunk["text"], questions)
            if ok:
                ans_res = generate_answer(raw_q, chunk, slot["marks"], client)
                scheme = generate_scheme({"question": raw_q, "marks": slot["marks"]}, chunk, client)
                questions.append(QuestionRecord(question=raw_q, answer=ans_res["answer"],
                                                marking_scheme=scheme, valid=True))
                slot_success = True
                break
        if not slot_success:
            questions.append(build_placeholder_question(slot))
    return questions"""
    add_code_block(doc, code_s3, "Snippet 6.3: Simplified Excerpt — Question Generation, Validation & Retry Loop (generation/generator.py)")

    # Snippet 4
    code_s4 = """def validate_marking_scheme(scheme: dict, expected_total: Union[int, float]) -> tuple[bool, list[str]]:
    # Examiner checkable criteria verification
    errors = []
    criteria = scheme.get("criteria", [])
    if not criteria:
        return False, ["Scheme contains no criteria."]
        
    point_sum = 0.0
    for c in criteria:
        m = c.get("marks", 0)
        if m <= 0: errors.append(f"Criterion {c.get('no')} has non-positive marks {m}")
        if not c.get("expected", "").strip(): errors.append(f"Criterion {c.get('no')} missing expected text")
        if not c.get("reason", "").strip(): errors.append(f"Criterion {c.get('no')} missing pedagogical reason")
        point_sum += float(m)
        
    if abs(point_sum - float(expected_total)) > 1e-4:
        errors.append(f"Criteria marks sum {point_sum:g} != expected {expected_total:g}")
    return len(errors) == 0, errors"""
    add_code_block(doc, code_s4, "Snippet 6.4: Marking Scheme Point Sum and Pedagogical Reason Validation (contracts.py)")

    # Snippet 5
    code_s5 = """def generate_diagram_fallback(question: str, criterion: str, expected: str, context: str, provider="ollama"):
    # Grounded multi-provider diagram text fallback
    if not is_context_sufficient(question, criterion, expected, context):
        return get_default_hand_drawn_guidance(expected)
        
    prompt = (f"The question requires a diagram. Provide clear, concise guidance for the examiner\\n"
              f"Question: {question}\\nCriterion: {criterion}\\nExpected Elements: {expected}\\n"
              f"Textbook Context: {context}\\nDo not claim to describe missing textbook figures.")
    try:
        if provider == "ollama":
            return call_ollama(prompt, timeout=15)
        elif provider == "openai":
            return call_openai(prompt, timeout=15)
        elif provider == "mock":
            return f"Examiner Guidance: Evaluate hand-drawn diagram for {expected} based on textbook context."
    except Exception as e:
        logger.warning(f"Fallback generation failed ({e}); falling back to default guidance.")
        return get_default_hand_drawn_guidance(expected)"""
    add_code_block(doc, code_s5, "Snippet 6.5: Multi-Provider Grounded Diagram Text Fallback (generation/diagram_fallback.py)")

    # Snippet 6
    code_s6 = r'''def format_docx_cell_content(cell, text: str, font_size_pt: float = 9.0, bold: bool = False):
    # Prevents cell overflow by injecting zero-width spaces (\u200B) into long tokens
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
    
    # Soft breakpoints at underscores, slashes, and hyphens
    safe_text = re.sub(r"([_/\-])", r"\1" + "\\u200B", text)
    run = p.add_run(safe_text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(font_size_pt)
    run.bold = bold'''
    add_code_block(doc, code_s6, "Snippet 6.6: Soft Breakpoint Insertion for Anti-Overflow Cell Layout (export_utils.py)")

    add_h2(doc, "6.2 Implementation")
    add_body_p(doc,
        "The project is structured across six cohesive modules, governed by central configuration parameters cataloged in Table 6.1.",
        space_after=8
    )
    headers_t61 = ["Configuration Parameter", "Default Value", "Environment Variable", "Operational Impact & Purpose"]
    data_t61 = [
        ["OLLAMA_MODEL", "llama3.1:8b", "OLLAMA_MODEL", "Local GGUF model identifier served by Ollama daemon."],
        ["OLLAMA_NUM_PARALLEL", "4 (clamped to 1)", "OLLAMA_NUM_PARALLEL", "KV-cache context concurrency; clamped to 1 on 4GB VRAM."],
        ["ALLOW_PARALLEL_OLLAMA", "False", "ALLOW_PARALLEL_OLLAMA", "Restricts Ollama worker threads to 1 unless high-VRAM GPU is set."],
        ["OLLAMA_INACTIVITY_TIMEOUT", "60.0", "OLLAMA_INACTIVITY_TIMEOUT", "Max seconds without streamed tokens before watchdog aborts."],
        ["MAX_SLOT_CALL_BUDGET", "6", "MAX_SLOT_CALL_BUDGET", "Upper ceiling on LLM sampling retries per blueprint slot."],
        ["MAX_CHUNK_WORDS", "350", "MAX_CHUNK_WORDS", "Target chunk word size for sliding-window section chunker."],
        ["OVERLAP_WORDS", "40", "OVERLAP_WORDS", "Sliding window word overlap between successive chunks."],
        ["ANSWER_MIN_SIMILARITY", "0.35", "ANSWER_MIN_SIMILARITY", "Minimum cosine similarity between model answer and chunk."],
        ["QUESTION_SIMILARITY_DUPLICATE", "0.85", "QUESTION_SIMILARITY_DUPLICATE", "Cosine similarity ceiling triggering duplicate retry."],
        ["DIAGRAM_FALLBACK_PROVIDER", "ollama", "DIAGRAM_FALLBACK_PROVIDER", "Provider for diagram guidance: {ollama, openai, gemini, mock}."],
        ["INSTITUTION_NAME", "Center of Excellence (CoE), AIML, Boston", "INSTITUTION_NAME", "Institution header printed on every page of exported papers."],
    ]
    add_custom_table(doc, "6.1", "Key Configuration Parameters and Environment Variables", headers_t61, data_t61, [1.5, 1.2, 1.5, 2.3])

    add_h2(doc, "6.3 System Screenshots & Interface Placeholders")
    add_body_p(doc,
        "The user interface, terminal runtime, and exported document artifacts are documented below via structured screenshot placeholders illustrating the operational workflow.",
        space_after=8
    )
    
    add_screenshot_placeholder(doc, "6.1", "Streamlit Web UI - Textbook Ingestion and Syllabus Upload Interface", "Streamlit browser tab displaying PDF textbook drag-and-drop, syllabus text upload, and extraction status")
    add_screenshot_placeholder(doc, "6.2", "Streamlit Web UI - Unit-to-Source Mapping and Topic Alignment Interface", "Streamlit interface showing unit-to-chapter dropdown selectors, auto-fill mapping scores, and covered topics")
    add_screenshot_placeholder(doc, "6.3", "Streamlit Web UI - Blueprint Configuration, Bloom's Bands, and Course Outcome Weights", "Blueprint settings panel showing 50M/100M preset selection, Bloom's band sliders (L1-L2, L3-L4, L5-L6), and CO weights")
    add_screenshot_placeholder(doc, "6.4", "Streamlit Web UI - Generated Question Paper, Verified Model Answers, and Itemized Marking Scheme Review", "Question paper view with expandable cards showing generated stems, OR alternative answers, and checkable criteria tables")
    add_screenshot_placeholder(doc, "6.5", "Local Ollama Server Execution Terminal Showing Llama 3.1 8B Model Serving and Concurrency Clamping", "Terminal window showing 'ollama serve' execution logs with OLLAMA_NUM_PARALLEL=1 and llama3.1:8b GGUF layer offloading")
    add_screenshot_placeholder(doc, "6.6", "Exported Faculty Question Paper Document in Microsoft Word (.docx) and Adobe PDF Formats", "Side-by-side view of exported .docx in Word and .pdf in Acrobat Reader displaying RVCE CoE header and tables")

def build_chapter_7(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 7: Software Testing")
    
    add_h2(doc, "7.1 Test cases")
    add_body_p(doc,
        "To verify software reliability, mathematical determinism, and pedagogical alignment, the project employs a comprehensive test suite executed through pytest. Table 7.1 details the test cases across unit, integration, validation, and layout categories, recording genuine execution outcomes.",
        space_after=8
    )
    headers_t71 = ["Test ID", "Test Module & Target", "Test Input & Preconditions", "Expected Behavioral Outcome", "Actual Result"]
    data_t71 = [
        ["TC-BP-01", "test_50_preset_structure", "build_blueprint(preset=50)", "5 units x 1 Q = 5 Qs; 10 marks each; sub-marks [5,5] or [10]; is_choice=False", "PASSED"],
        ["TC-BP-02", "test_100_preset_structure", "build_blueprint(preset=100)", "5 units x 2 Qs = 10 Qs; 20 marks each; alternative_groups U1-U5; is_choice=True", "PASSED"],
        ["TC-BP-03", "test_mirror_property_pairs", "Mirrored choice questions", "Paired OR questions share identical sub-question mark splits and cognitive bands", "PASSED"],
        ["TC-BP-04", "test_invalid_weights_rejected", "BT weights sum = 0.90", "validate_weights returns False with warning; blueprint building halted", "PASSED"],
        ["TC-BP-05", "test_outcome_count_limits", "COs count < 4 or > 6", "validate_outcomes returns False enforcing MIN_COS=4, MAX_COS=6 bounds", "PASSED"],
        ["TC-BP-06", "test_determinism_with_seed", "seed=42 across runs", "Generated blueprint slots and levels match identically across repeated runs", "PASSED"],
        ["TC-IG-01", "test_select_single_chapter", "select_chunks_for_unit", "Returned chunks strictly restricted to selected chapter; foreign chapters excluded", "PASSED"],
        ["TC-IG-02", "test_section_divider_pages", "Thin/divider pages (<150w)", "Page filter flags thin pages; non-content divider chunks excluded from generation", "PASSED"],
        ["TC-GN-01", "test_slot_never_dropped", "Empty chunk edge case", "Unfilled slot preserved as structured placeholder; marks sum maintained", "PASSED"],
        ["TC-GN-02", "test_duplicate_detection", "Cosine similarity >= 0.85", "Duplicate question stem rejected; LLM retry loop triggered", "PASSED"],
        ["TC-GN-03", "test_banned_deictic_refs", "Stem with 'as seen above'", "Validator flags deictic reference; question regenerated without self-reference", "PASSED"],
        ["TC-GN-04", "test_circular_question", "Tautological question stem", "Circular phrasing rejected; prompts re-sampled with diverse Bloom's verb", "PASSED"],
        ["TC-MS-01", "test_scheme_validation", "Criteria marks sum check", "Scheme criteria marks sum exactly to question marks; non-positive marks rejected", "PASSED"],
        ["TC-MS-02", "test_or_splitting_answers", "Choice question answers", "Model answers split cleanly with OR; twin branches exhibit parity in depth", "PASSED"],
        ["TC-DF-01", "test_figure_usability", "Valid vs 0-byte image", "fitz.Pixmap identifies readable images; corrupt/empty images flagged unusable", "PASSED"],
        ["TC-DF-02", "test_fallback_ollama", "Missing textbook figure", "Grounded text diagram fallback generated based on question & context", "PASSED"],
        ["TC-DF-03", "test_fallback_missing_creds", "Unset API key provider", "Clean fallback to default hand-drawn diagram guidance without crash", "PASSED"],
        ["TC-EX-01", "test_pdf_bbox_margins", "PyMuPDF text span audit", "All text bounding boxes strictly contained within page margins and table cells", "PASSED"],
        ["TC-EX-02", "test_institution_header", "PDF / DOCX export", "Institution header string from config.INSTITUTION_NAME appears on every page of exported documents", "PASSED"],
    ]
    add_custom_table(doc, "7.1", "Comprehensive Software Test Cases and Execution Results", headers_t71, data_t71, [0.8, 1.4, 1.5, 2.1, 0.7])

    add_h2(doc, "7.2 Testing and Validations")
    add_body_p(doc,
        "The automated test suite comprises 259 tests organized across 32 test files in tests/. Executed via pytest in the Python 3.12 virtual environment, the entire suite completes in approximately 22.55 seconds with zero failures (100% pass rate). Table 7.2 presents the module-wise distribution of passing tests across all 32 test files.",
        space_after=8
    )
    headers_t72 = ["Test Module File", "Test Focus Area & Key Verifications", "Passing Tests", "Status"]
    data_t72 = [
        ["tests/test_answers.py", "Model answer generation, OR splitting, depth parity", "9", "PASSED"],
        ["tests/test_blooms.py", "Verb bank uniqueness, normalization, sampling, level validation", "4", "PASSED"],
        ["tests/test_blueprint.py", "50M & 100M presets, mirror property, deficit balancing, seeds", "17", "PASSED"],
        ["tests/test_chapter_filter.py", "Multi-book chapter selection, page ranges, filter summaries", "5", "PASSED"],
        ["tests/test_content_quality_fixes.py", "Slot retention, duplicate detection, CO alignment, deictic ban", "14", "PASSED"],
        ["tests/test_content_quality_part_e.py", "Hallucinated token flagging, technical term extraction", "10", "PASSED"],
        ["tests/test_content_quality_phase2.py", "Phase 2 quality regressions and groundedness checks", "16", "PASSED"],
        ["tests/test_diagram_fallback.py", "Figure usability, multi-provider fallbacks, network timeouts", "19", "PASSED"],
        ["tests/test_export.py", "DOCX & PDF export formatting, cell wrapping, soft breakpoints", "10", "PASSED"],
        ["tests/test_figures.py", "Vector and raster figure extraction, caption indexing", "6", "PASSED"],
        ["tests/test_generation.py", "End-to-end question generation pipelines and contracts", "4", "PASSED"],
        ["tests/test_generation_diagnostics.py", "Inference timeouts, worker clamping, call budgets", "10", "PASSED"],
        ["tests/test_generation_stability.py", "Stability benchmarks, memory retention, stream watchdog", "13", "PASSED"],
        ["tests/test_ingestion.py", "PDF text parsing, structural layout, font size heuristics", "4", "PASSED"],
        ["tests/test_library.py", "Multi-textbook loading, SHA-256 caching, chapter listing", "9", "PASSED"],
        ["tests/test_llm_mapper.py", "LLM-assisted syllabus topic mapping and confidence scoring", "5", "PASSED"],
        ["tests/test_marking_scheme.py", "Criteria point sums, pedagogical reason validation", "7", "PASSED"],
        ["tests/test_multibook.py", "Multi-book cross-referencing and syllabus alignment", "4", "PASSED"],
        ["tests/test_optional_mapping.py", "Optional unit mapping and fallback heuristics", "5", "PASSED"],
        ["tests/test_page_filter.py", "Front-matter exclusion, TOC detection, index filtering", "10", "PASSED"],
        ["tests/test_paper_preset.py", "Preset data contracts and mark allocation structures", "5", "PASSED"],
        ["tests/test_perf.py", "Performance benchmarks and timing constraints", "3", "PASSED"],
        ["tests/test_performance.py", "Concurrency clamping and memory profile constraints", "4", "PASSED"],
        ["tests/test_performance_pipeline.py", "End-to-end pipeline latency and throughput", "4", "PASSED"],
        ["tests/test_regenerate_missing_slots.py", "Unfilled slot recovery, merge order and retry handling", "6", "PASSED"],
        ["tests/test_regressions.py", "Historical bug fix regressions and mapping integrations", "22", "PASSED"],
        ["tests/test_retrieval.py", "BGE dense vector scoring, edge cases, cosine thresholds", "2", "PASSED"],
        ["tests/test_revised_blooms.py", "2D taxonomy matrix, knowledge dimensions, KD prompts", "10", "PASSED"],
        ["tests/test_scheme.py", "Syllabus PDF parsing, topic semantic mapping, fallbacks", "9", "PASSED"],
        ["tests/test_slots.py", "Slot generation, placeholder handling and blueprint constraints", "3", "PASSED"],
        ["tests/test_totals.py", "Cumulative totals, choice weighting, deviation analysis", "6", "PASSED"],
        ["tests/test_unit_coherence.py", "Unit source partitioning and chapter coverage balance", "4", "PASSED"],
        ["Total Passing Test Suite", "Comprehensive System Verification (32 test files, Duration: ~22.55s)", "259", "100% PASS"],
    ]
    add_custom_table(doc, "7.2", "Pytest Automated Test Suite Summary Across Functional Modules", headers_t72, data_t72, [1.8, 2.6, 1.1, 1.0])

def build_chapter_8(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 8: Conclusion")
    add_body_p(doc,
        "This internship project has successfully developed, verified, and delivered a local, zero-cost Retrieval-Augmented Generation (RAG) Question Paper Generator that runs locally and offline by default tailored for academic institutions following Outcome-Based Education (OBE). Built and tested at RVCE Boston AI Research and Business Solutions, the system provides a robust technological solution to the long-standing tension between academic automation and intellectual property confidentiality.",
        space_after=8
    )
    add_body_p(doc,
        "By integrating dense vector embeddings (BAAI/bge-small-en-v1.5) with local open-weights foundation models (Meta Llama 3.1 8B served via Ollama), the platform avoids recurring cloud API expenses and protects sensitive institutional examination materials from third-party exposure. The deficit-based greedy allocation engine enforces target Bloom's Taxonomy cognitive bands and Course Outcome weightages across 50-mark standard and 100-mark mirrored choice presets. Furthermore, the synthesis of itemized examiner marking schemes, multi-provider diagram text fallbacks, and anti-overflow document layout engines ensures that faculty members receive publication-ready assessment instruments that meet rigorous university examination standards.",
        space_after=8
    )
    add_body_p(doc,
        "The 259 automated test cases verify correctness of blueprint allocation, Bloom\u2019s verb enforcement, duplicate detection, marking scheme point sums, diagram fallback resilience, and document layout margin containment. The resulting prototype demonstrates that outcome-aligned, locally-executed examination generation is technically feasible without cloud dependencies or recurring cost, reducing the mechanical steps of paper assembly while preserving full faculty control over content and difficulty.",
        space_after=8
    )

def build_chapter_9_appendix(doc):
    doc.add_page_break()
    add_h1(doc, "Chapter 9: Future Enhancements")
    add_body_p(doc,
        "While the current system delivers a fully functional, zero-cost question generation pipeline, several promising architectural avenues exist for future enhancement:",
        space_after=6
    )
    add_bullet_p(doc, "Integrating local Vision-Language Models (such as LLaVA 1.6 or Qwen2-VL-7B) to directly interpret complex circuit diagrams, architectural flowcharts, and mathematical plots extracted from textbooks, enabling the generation of diagram-based analytical questions without relying on text heuristics.", bold_prefix="1. Multimodal Vision Integration: ")
    add_bullet_p(doc, "Extending the marking scheme engine to automatically grade scanned handwritten student answer scripts via local OCR and vision models, comparing student responses against the itemized criteria rubrics generated during paper creation.", bold_prefix="2. Automated Script Evaluation: ")
    add_bullet_p(doc, "Developing direct export plugins for institutional Learning Management Systems (LMS) such as Moodle and Canvas, enabling seamless import of questions into digital question banks via standard QTI 2.1 and Moodle XML formats.", bold_prefix="3. LMS Integration: ")
    add_bullet_p(doc, "Providing a flexible rubric editor allowing academic departments to customize pedagogical criteria types, partial credit rules, and penalty schemes for laboratory and project-based evaluations.", bold_prefix="4. Dynamic Rubric Customization: ")

    doc.add_page_break()
    add_h1(doc, "Appendix")
    add_h2(doc, "Appendix A: Sample System Prompts")
    prompt_q = """You are an expert university examiner setting questions for a Master of Computer Applications (MCA) examination.
Generate a single clear, unambiguous examination question based strictly on the provided textbook context.
- Cognitive Level: {level} (Bloom's Taxonomy)
- Target Marks: {marks} marks
- Target Action Verb: Start the question with '{verb}'
- Knowledge Dimension: {knowledge_dimension}
- Context Passages:
\"\"\"{context}\"\"\"
Rules:
1. The question must end with a question mark '?'.
2. Do not use deictic references like 'as discussed in the text' or 'in this chapter'.
3. The question must be completely answerable using only the provided context.
Output only the question text."""
    add_code_block(doc, prompt_q, "Listing A.1: Question Generation Prompt Template (generation/prompts.py)")

    prompt_s = """You are an examiner constructing an itemized marking scheme for an academic examination question.
Question: \"{question}\" (Marks: {marks}, Level: {level})
Model Answer: \"{answer}\"
Textbook Context: \"{context}\"
Generate an itemized criteria breakdown in valid JSON format:
{
  "total_marks": {marks},
  "criteria": [
    {
      "no": 1,
      "criterion": "Short title",
      "expected": "Specific keywords, steps, or items examiner looks for",
      "marks": 2.0,
      "kind": "definition | explanation | points | diagram | steps",
      "reason": "Pedagogical justification for why this part earns these marks",
      "partial_credit": "How marks are awarded for incomplete answers"
    }
  ],
  "notes": "General guidance for examiner"
}
Criteria marks must sum exactly to {marks}. Output JSON only."""
    add_code_block(doc, prompt_s, "Listing A.2: Marking Scheme Generation Prompt Template (generation/prompts.py)")

    add_h2(doc, "Appendix B: Textbook Chunk JSON Schema")
    chunk_schema = """{
  "chunk_id": "book1_c02_s03_0014",
  "source": "data/samples/sample_book.pdf",
  "book_id": "sample_book",
  "chapter": "Chapter 2: Relational Data Models",
  "section": "Section 2.3: Integrity Constraints",
  "page_start": 42,
  "page_end": 43,
  "text": "Entity integrity ensures that no primary key value can be null...",
  "word_count": 284,
  "co_scores": {
    "CO1": 0.32,
    "CO2": 0.84,
    "CO3": 0.21,
    "CO4": 0.15
  }
}"""
    add_code_block(doc, chunk_schema, "Listing B.1: Processed Textbook Chunk JSON Schema (data/processed/chunks.json)")

def build_bibliography(doc):
    doc.add_page_break()
    add_h1(doc, "Bibliography")
    
    references = [
        "[1] B. S. Bloom, M. D. Engelhart, E. J. Furst, W. H. Hill, and D. R. Krathwohl, Taxonomy of Educational Objectives: The Classification of Educational Goals. Handbook I: Cognitive Domain, New York: David McKay Company, 1956.",
        "[2] L. W. Anderson and D. R. Krathwohl (Eds.), A Taxonomy for Learning, Teaching, and Assessing: A Revision of Bloom's Taxonomy of Educational Objectives, New York: Longman, 2001.",
        "[3] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela, \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
        "[4] R. Mitkov, L. A. Ha, and N. Karamanis, \"A Computer-Aided Environment for Generating Multiple-Choice Tests,\" Natural Language Engineering, vol. 12, no. 2, pp. 177–194, 2006.",
        "[5] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, \"Attention Is All You Need,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 5998–6008, 2017.",
        "[6] N. Reimers and I. Gurevych, \"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\" in Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992, 2019.",
        "[7] S. Xiao, Z. Liu, P. Zhang, and N. Muennighoff, \"C-Pack: Packaged Resources to Advance General Chinese and English Embedding,\" arXiv preprint arXiv:2309.07597, 2023.",
        "[8] Meta AI, \"The Llama 3 Herd of Models,\" arXiv preprint arXiv:2407.21783, 2024.",
        "[9] Ollama Authors, \"Ollama: Get up and running with large language models locally,\" GitHub Repository, https://github.com/ollama/ollama, 2024.",
        "[10] J. McKie et al., \"PyMuPDF: High-performance Python bindings for MuPDF,\" Artifex Software, https://github.com/pymupdf/PyMuPDF, 2024.",
        "[11] ReportLab Authors, \"ReportLab PDF Generation User Guide,\" ReportLab Europe Ltd., https://www.reportlab.com/docs/reportlab-userguide.pdf, 2024."
    ]
    
    for ref in references:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)

print("Chapters 5 to 9 and Bibliography built successfully")
