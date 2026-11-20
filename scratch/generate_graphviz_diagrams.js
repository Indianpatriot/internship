const fs = require("fs");
const path = require("path");
const { instance } = require("./node_modules/@viz-js/viz");

const SVG_DIR = "scratch/diagrams_svg";
if (!fs.existsSync(SVG_DIR)) {
    fs.mkdirSync(SVG_DIR, { recursive: true });
}

// 4.1: Five full-width horizontal layers stacked top to bottom, 5 or 6 short labels per layer, no crossing arrows.
const DOT_FIG_4_1 = `
digraph SystemArchitecture {
    rankdir=TB;
    nodesep=0.25;
    ranksep=0.4;
    fontname="Helvetica,Arial,sans-serif";
    splines=ortho;
    node [fontname="Helvetica,Arial,sans-serif", fontsize=9, shape=box, style="rounded,filled", fillcolor="#FFFFFF", color="#CBD5E0", penwidth=1.1, width=1.7, height=0.6];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8, color="#4A5568", penwidth=1.1, arrowsize=0.7];

    subgraph cluster_layer1 {
        label="Presentation & User Interaction Layer (Streamlit Web Dashboard)";
        fontname="Helvetica-Bold"; fontsize=10.5; fontcolor="#1A365D"; style="rounded,filled"; fillcolor="#EBF8FF"; color="#3182CE"; penwidth=1.3;
        rank=same;
        l1_1 [label="Textbook & Syllabus\\nUpload Interface"];
        l1_2 [label="Unit-to-Chapter\\nSource Mapping"];
        l1_3 [label="Preset & Weight\\nConfiguration Panel"];
        l1_4 [label="Question & Scheme\\nReview / Editor"];
        l1_5 [label="Dual-Format Exporter\\n(Word & PDF)"];
    }

    subgraph cluster_layer2 {
        label="Application Orchestration & Planning Layer";
        fontname="Helvetica-Bold"; fontsize=10.5; fontcolor="#234E52"; style="rounded,filled"; fillcolor="#E6FFFA"; color="#319795"; penwidth=1.3;
        rank=same;
        l2_1 [label="Greedy Deficit\\nBlueprint Engine"];
        l2_2 [label="Exam Presets\\n(50M / 100M Choice)"];
        l2_3 [label="Unit Source\\nFilter Mapping"];
        l2_4 [label="Bloom Band & Outcome\\nValidator"];
        l2_5 [label="Cumulative Totals &\\nDeviation Tracker"];
    }

    subgraph cluster_layer3 {
        label="Ingestion & Semantic Retrieval Subsystem";
        fontname="Helvetica-Bold"; fontsize=10.5; fontcolor="#1C4532"; style="rounded,filled"; fillcolor="#F0FFF4"; color="#38A169"; penwidth=1.3;
        rank=same;
        l3_1 [label="PyMuPDF Parser &\\nHeader/Footer Filter"];
        l3_2 [label="TOC & Heading\\nStructure Extractor"];
        l3_3 [label="Sliding Window\\nSection Chunker"];
        l3_4 [label="BGE-small-en-v1.5\\nDense Vector Model"];
        l3_5 [label="Figure Extractor &\\nRaster/Vector Store"];
    }

    subgraph cluster_layer4 {
        label="Generation & Pedagogical Validation Core";
        fontname="Helvetica-Bold"; fontsize=10.5; fontcolor="#44337A"; style="rounded,filled"; fillcolor="#FAF5FF"; color="#805AD5"; penwidth=1.3;
        rank=same;
        l4_1 [label="Bloom Verb (L1-L6) &\\n2D KD Prompt Engine"];
        l4_2 [label="Local Ollama Client\\n(Llama 3.1 8B GGUF)"];
        l4_3 [label="Model Answer Generator\\n(OR Parity Splitting)"];
        l4_4 [label="Itemized Marking\\nScheme Formulator"];
        l4_5 [label="Grounded Diagram\\nText Fallback Provider"];
        l4_6 [label="Pedagogical Validator\\n(Duplicate/Deictic Ban)"];
    }

    subgraph cluster_layer5 {
        label="Persistence, Caching & Document Export Engine";
        fontname="Helvetica-Bold"; fontsize=10.5; fontcolor="#742A2A"; style="rounded,filled"; fillcolor="#FFF5F5"; color="#E53E3E"; penwidth=1.3;
        rank=same;
        l5_1 [label="SHA-256 Ingestion\\nCache (.cache/ingestion)"];
        l5_2 [label="Prompt Hash Generation\\nCache (.cache/generation)"];
        l5_3 [label="Extracted Figures\\nDirectory Store"];
        l5_4 [label="Academic DOCX Builder\\n(python-docx Wrapping)"];
        l5_5 [label="Academic PDF Builder\\n(ReportLab Canvas & Header)"];
    }

    // Direct, clean layer-to-layer connections without crossing
    l1_1 -> l2_1 [style=invis];
    l1_2 -> l2_2 [style=invis];
    l1_3 -> l2_3 [style=invis];
    l1_4 -> l2_4 [style=invis];
    l1_5 -> l2_5 [style=invis];

    l2_1 -> l3_1 [style=invis];
    l2_3 -> l3_3 [style=invis];
    l2_5 -> l3_5 [style=invis];

    l3_1 -> l4_1 [style=invis];
    l3_3 -> l4_3 [style=invis];
    l3_5 -> l4_5 [style=invis];

    l4_1 -> l5_1 [style=invis];
    l4_3 -> l5_3 [style=invis];
    l4_5 -> l5_5 [style=invis];

    // Clean inter-layer spine arrows
    l1_3 -> l2_1 [label=" Target Specs "];
    l2_3 -> l3_3 [label=" Unit Chunks "];
    l3_4 -> l4_1 [label=" Scored Passages "];
    l4_6 -> l5_4 [label=" Validated Exam Records "];
}
`;

// 4.2 Context diagram
const DOT_FIG_4_2 = `
digraph ContextDiagram {
    rankdir=LR;
    nodesep=0.7;
    ranksep=0.8;
    fontname="Helvetica,Arial,sans-serif";
    node [fontname="Helvetica,Arial,sans-serif", fontsize=9.5, penwidth=1.2];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8.5, color="#2D3748", penwidth=1.1, arrowsize=0.75];

    faculty [
        label="FACULTY EXAMINER\\n(Question Setter)\\n[Syllabus, Weights, Books]",
        shape=box, style="filled,rounded", fillcolor="#EDF2F7", color="#2B6CB0", margin="0.15,0.1"
    ];

    ollama [
        label="LOCAL OLLAMA DAEMON\\n[llama3.1:8b GGUF]\\n(Concurrency Clamped = 1)",
        shape=box, style="filled,rounded", fillcolor="#FAF5FF", color="#805AD5", margin="0.15,0.1"
    ];

    storage [
        label="LOCAL STORAGE & CACHE\\n[.cache/, chunks.json, figures/]\\n(SHA-256 Hashing)",
        shape=box, style="filled,rounded", fillcolor="#F0FFF4", color="#38A169", margin="0.15,0.1"
    ];

    exports [
        label="PUBLICATION EXPORTS\\n[DOCX & PDF Question Papers]\\n(Student & Faculty Copies)",
        shape=box, style="filled,rounded", fillcolor="#FFF5F5", color="#E53E3E", margin="0.15,0.1"
    ];

    system [
        label="0.0\\nLOCAL RAG QUESTION\\nPAPER GENERATOR\\n\\n(Streamlit Dashboard,\\nEmbeddings & Greedy Allocator)",
        shape=circle, style="filled", fillcolor="#EBF8FF", color="#2B6CB0",
        width=2.4, fixedsize=true, fontsize=9.5, fontname="Helvetica-Bold"
    ];

    faculty -> system [label="1. Prescribed PDFs & Weights", color="#2B6CB0"];
    system -> faculty [label="6. Review & Editable Stems", color="#2B6CB0"];

    system -> ollama  [label="3. Local Loopback Prompts", color="#805AD5"];
    ollama -> system  [label="4. Synthesized Stems & Rubrics", color="#805AD5"];

    system -> storage [label="2. Cache Chunks & Vectors", color="#38A169"];
    storage -> system [label="2a. Indexed Retrieval", color="#38A169"];

    system -> exports [label="5. Anti-Overflow Formatted Output", color="#E53E3E"];
}
`;

// 5.1 Level 1 DFD: Clean layout, no overlapping edge labels or lines through text
const DOT_FIG_5_1 = `
digraph DFDLevel1 {
    rankdir=TB;
    nodesep=0.4;
    ranksep=0.45;
    fontname="Helvetica,Arial,sans-serif";
    node [fontname="Helvetica,Arial,sans-serif", fontsize=9, penwidth=1.2];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8, color="#4A5568", penwidth=1.1, arrowsize=0.75];

    subgraph cluster_top {
        rank=same;
        faculty [label="Faculty Examiner\\n[Input & Review]", shape=box, style="filled,rounded", fillcolor="#EDF2F7", color="#2C5282", margin="0.12,0.08"];
        ollama  [label="Local Ollama Service\\n[Llama 3.1 8B LLM]", shape=box, style="filled,rounded", fillcolor="#FAF5FF", color="#805AD5", margin="0.12,0.08"];
        style=invis;
    }

    subgraph cluster_row1 {
        rank=same;
        p1 [label="1.0\\nPDF Ingestion &\\nStructure Parsing", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        p2 [label="2.0\\nSemantic Embedding\\n& CO Scoring", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        p3 [label="3.0\\nDeficit Greedy\\nBlueprint Allocator", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        style=invis;
    }

    subgraph cluster_stores {
        rank=same;
        d1 [label="D1: Textbook Chunks & Figures\\n[Text, TOC, Vector Scores]", shape=cylinder, style=filled, fillcolor="#FEFCBF", color="#B7791F", margin="0.15,0.08"];
        d2 [label="D2: Blueprint Target Slots\\n[Unit, Level, Marks, CO]", shape=cylinder, style=filled, fillcolor="#FEFCBF", color="#B7791F", margin="0.15,0.08"];
        style=invis;
    }

    subgraph cluster_row2 {
        rank=same;
        p4 [label="4.0\\nPassage Retrieval\\n& Context Assembly", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        p5 [label="5.0\\nQuestion, Answer\\n& Scheme Generator", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        p6 [label="6.0\\nMulti-Tier Quality\\nValidation & Retry", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        style=invis;
    }

    subgraph cluster_row3 {
        rank=same;
        d3 [label="D3: Validated Exam Records\\n[Passed Questions & Schemes]", shape=cylinder, style=filled, fillcolor="#FEFCBF", color="#B7791F", margin="0.15,0.08"];
        p7 [label="7.0\\nDual-Format Document\\nExporter (Word/PDF)", shape=circle, style=filled, fillcolor="#EBF8FF", color="#2B6CB0", width=1.4];
        style=invis;
    }

    // Connectors
    faculty -> p1 [label="Upload PDFs"];
    faculty -> p3 [label="Blueprint Targets"];
    p1 -> p2 [label="Raw Text"];
    p2 -> d1 [label="Scored Chunks"];
    p3 -> d2 [label="Slots List"];

    d1 -> p4 [label="Candidate Chunks"];
    d2 -> p4 [label="Target Slot"];
    p4 -> p5 [label="Prompt Context"];

    p5 -> ollama [label="Inference Query"];
    ollama -> p5 [label="Generated Tokens"];

    p5 -> p6 [label="Draft Records"];
    p6 -> p5 [label="Retry (Budget <= 6)", color="#E53E3E", style=dashed, constraint=false];
    p6 -> d3 [label="Passed Records"];

    d3 -> p7 [label="Full Paper Data"];
    p7 -> faculty [label="DOCX & PDF Papers"];
}
`;

// 5.2 End-to-End Generation and Validation Workflow: Clean flowchart, typo fixed ("Budget Budget <= 6" -> "Retry (Budget <= 6)")
const DOT_FIG_5_2 = `
digraph WorkflowDiagram {
    rankdir=TB;
    nodesep=0.3;
    ranksep=0.3;
    fontname="Helvetica,Arial,sans-serif";
    node [fontname="Helvetica,Arial,sans-serif", fontsize=9, shape=box, style="filled,rounded", penwidth=1.1, margin="0.12,0.08"];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8, color="#2B6CB0", penwidth=1.1, arrowsize=0.75];

    subgraph cluster_workflow {
        label="End-to-End Generation and Validation Workflow";
        fontsize=11; fontname="Helvetica-Bold"; fontcolor="#1A365D"; style="filled,rounded"; fillcolor="#F7FAFC"; color="#CBD5E0"; penwidth=1.3;

        step1 [label="1. Faculty Configures Blueprint Parameters (Preset 50M/100M, BT Ranges, CO Targets)", fillcolor="#EBF8FF", color="#3182CE"];
        step2 [label="2. Greedy Deficit Engine Allocates Units, Marks, Bloom Levels & Mirrored Choice Pairs", fillcolor="#E6FFFA", color="#319795"];
        step3 [label="3. Unit-Source Filter Selects Candidate Text Chunks Matching Mapped Book & Chapters", fillcolor="#F0FFF4", color="#38A169"];
        step4 [label="4. Top Semantic Chunks Ranked by Course Outcome Relevance Vectors (BGE Embeddings)", fillcolor="#F0FFF4", color="#38A169"];
        step5 [label="5. Prompt Assembly Synthesizes Question Request with Target Bloom Verb & Knowledge Dimension", fillcolor="#FAF5FF", color="#805AD5"];
        step6 [label="6. Local Ollama LLM Generates Draft Question Stem (llama3.1:8b, Inactivity Watchdog <= 60s)", fillcolor="#FAF5FF", color="#805AD5"];
        step7 [label="7. Quality Validator Verifies Question: Bloom Verb Compliance, Cosine Sim < 0.85 & Deictic Ban", fillcolor="#FFF5F5", color="#E53E3E"];
        
        step8_branch [label="Quality Decision: Valid Question Stem?", shape=diamond, fillcolor="#FEFCBF", color="#D69E2E", style=filled];
        step8_retry  [label="7a. Retry Generation with Shifted Verb & New Seed (Budget <= 6)", fillcolor="#FED7D7", color="#E53E3E"];
        
        step9 [label="8. Grounded Model Answer Synthesizer Crafts Solutions with Parity-Checked OR Branches", fillcolor="#FAF5FF", color="#805AD5"];
        step10[label="9. Itemized Marking Scheme Formulated: Criteria Rubrics, Expected Points, Marks & Reasons", fillcolor="#FAF5FF", color="#805AD5"];
        step11[label="10. Diagram Usability Checker Inspects Figures; Triggers Grounded Diagram Text Fallback if Absent", fillcolor="#FEFCBF", color="#D69E2E"];
        step12[label="11. Scheme Verification Confirms Criteria Marks Sum Exactly to Question Total Marks", fillcolor="#E6FFFA", color="#319795"];
        step13[label="12. Dual-Format Document Builder Assembles Student & Faculty Copies with Anti-Overflow Rules", fillcolor="#EBF8FF", color="#3182CE"];
        step14[label="13. Faculty Inspects, Edits, and Exports Publication-Ready Assessment Packages (.docx / .pdf)", fillcolor="#EDF2F7", color="#2C5282"];

        step1 -> step2 -> step3 -> step4 -> step5 -> step6 -> step7 -> step8_branch;
        step8_branch -> step8_retry [label=" FAIL ", color="#E53E3E", fontcolor="#E53E3E"];
        step8_retry -> step5 [label=" Re-sample ", color="#E53E3E", style=dashed];
        step8_branch -> step9 [label=" PASS ", color="#38A169", fontcolor="#38A169"];
        step9 -> step10 -> step11 -> step12 -> step13 -> step14;
    }
}
`;

// 5.3 Module interaction: Clean horizontal/vertical hybrid, no arrows crossing text
const DOT_FIG_5_3 = `
digraph ModuleInteraction {
    rankdir=LR;
    nodesep=0.45;
    ranksep=0.6;
    fontname="Helvetica,Arial,sans-serif";
    node [fontname="Helvetica,Arial,sans-serif", fontsize=9, shape=box, style="filled,rounded", penwidth=1.2, margin="0.12,0.08"];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8, color="#4A5568", penwidth=1.1, arrowsize=0.75];

    subgraph cluster_presentation {
        label="Presentation & Export";
        fontsize=10; fontname="Helvetica-Bold"; fontcolor="#1A365D"; style="filled,rounded"; fillcolor="#EBF8FF"; color="#3182CE";
        app_ui   [label="app.py\\nStreamlit Web Dashboard\\n(UI Tabs, Review & Session)", fillcolor="#FFFFFF", color="#3182CE"];
        export_m [label="export_utils.py\\nDOCX & PDF Exporters\\n(Anti-Overflow & Table Layout)", fillcolor="#FFFFFF", color="#3182CE"];
    }

    contracts [
        label="contracts.py\\n[Core Data Contracts & Schemas]\\n* Slot, QuestionRecord, MarkingScheme\\n* SchemeCriterion, Figure, Weights",
        shape=box, style="filled,rounded", fillcolor="#FEFCBF", color="#B7791F",
        fontsize=9.5, fontname="Helvetica-Bold", margin="0.2,0.12"
    ];

    subgraph cluster_ingest_retrieval {
        label="Ingestion & Retrieval Subsystem";
        fontsize=10; fontname="Helvetica-Bold"; fontcolor="#1C4532"; style="filled,rounded"; fillcolor="#F0FFF4"; color="#38A169";
        ingest_m  [label="ingestion/\\n(pdf_extract, chunker,\\nheading_detect, library)", fillcolor="#FFFFFF", color="#38A169"];
        retriev_m [label="retrieval/\\n(co_mapper, sources,\\nfigure_search, llm_mapper)", fillcolor="#FFFFFF", color="#38A169"];
    }

    subgraph cluster_plan_gen {
        label="Blueprint Planning & Generation";
        fontsize=10; fontname="Helvetica-Bold"; fontcolor="#44337A"; style="filled,rounded"; fillcolor="#FAF5FF"; color="#805AD5";
        blueprint_m [label="blueprint.py & presets/\\n(Deficit Greedy Allocation,\\nTotals, Revised Taxonomy)", fillcolor="#FFFFFF", color="#805AD5"];
        generate_m  [label="generation/\\n(generator, prompts, ollama_client,\\nscheme_gen, diagram_fallback)", fillcolor="#FFFFFF", color="#805AD5"];
    }

    // Dependencies to central contracts
    app_ui      -> contracts [label="Validates"];
    export_m    -> contracts [label="Renders"];
    ingest_m    -> contracts [label="Yields"];
    retriev_m   -> contracts [label="Filters"];
    blueprint_m -> contracts [label="Produces"];
    generate_m  -> contracts [label="Builds"];

    // Pipeline flow
    app_ui -> ingest_m      [label="Upload", style=dotted];
    app_ui -> blueprint_m   [label="Configure", style=dotted];
    blueprint_m -> generate_m [label="Slots", style=dotted];
    ingest_m -> retriev_m   [label="Pass Chunks", style=dotted];
    retriev_m -> generate_m [label="Context", style=dotted];
    generate_m -> export_m  [label="Export Data", style=dotted];
}
`;

// 5.4 Data models: Two horizontal rows so the image is close to page width and readable (>= 8pt)
const DOT_FIG_5_4 = `
digraph DataModels {
    rankdir=TB;
    newrank=true;
    nodesep=0.35;
    ranksep=0.65;
    fontname="Helvetica,Arial,sans-serif";
    node [fontname="Helvetica,Arial,sans-serif", fontsize=8.5, shape=record, style="filled", fillcolor="#FFFFFF", color="#2D3748", penwidth=1.2];
    edge [fontname="Helvetica,Arial,sans-serif", fontsize=8.5, color="#4A5568", penwidth=1.2, arrowsize=0.75];

    {
        rank=same;
        PaperPreset [
            label="{ PaperPreset | + name: str\\l+ units: list[UnitPlan]\\l+ has_choice: bool\\l+ attempt_marks: int\\l+ generated_marks: int\\l }",
            fillcolor="#EBF8FF", color="#3182CE", width=2.6
        ];
        Weights [
            label="{ Weights (TypedDict) | + bt: dict[str, float]\\l+ co: dict[str, float]\\l }",
            fillcolor="#E6FFFA", color="#319795", width=2.0
        ];
        Slot [
            label="{ Slot (TypedDict) | + unit: int\\l+ question_no: int\\l+ sub_index: int | str\\l+ co: str (e.g. CO1)\\l+ level: str (L1-L6)\\l+ marks: int\\l+ alternative_group: Optional[str]\\l+ kd: str (KnowledgeDimension)\\l }",
            fillcolor="#FAF5FF", color="#805AD5", width=3.0
        ];
        PaperPreset -> Weights -> Slot [style=invis];
    }

    {
        rank=same;
        QuestionRecord [
            label="{ QuestionRecord (TypedDict) | + id: str (e.g. 1(a))\\l+ question: str\\l+ answer: str\\l+ answer_alternatives: list[str]\\l+ level: str (L1-L6)\\l+ co: str (CO1-CO6)\\l+ marks: int\\l+ book_id: str\\l+ chapter: str | int\\l+ valid: bool\\l+ marking_scheme: MarkingScheme\\l }",
            fillcolor="#F0FFF4", color="#38A169", width=2.7
        ];
        MarkingScheme [
            label="{ MarkingScheme (TypedDict) | + total_marks: int | float\\l+ criteria: list[SchemeCriterion]\\l+ notes: Optional[str]\\l+ is_fallback: bool\\l+ reference_figures: list[Figure]\\l+ diagram_fallback: Optional[str]\\l }",
            fillcolor="#FEFCBF", color="#B7791F", width=2.6
        ];
        SchemeCriterion [
            label="{ SchemeCriterion (TypedDict) | + no: int\\l+ criterion: str\\l+ expected: str\\l+ marks: int | float\\l+ kind: str\\l+ reason: str\\l+ partial_credit: Optional[str]\\l+ diagram_fallback: Optional[str]\\l }",
            fillcolor="#FFF5F5", color="#E53E3E", width=2.5
        ];
        Figure [
            label="{ Figure (TypedDict) | + figure_id: str\\l+ book_id: str\\l+ page: int\\l+ bbox: tuple[float, 4]\\l+ image_path: str\\l+ caption: str\\l }",
            fillcolor="#EDF2F7", color="#4A5568", width=1.9
        ];
        QuestionRecord -> MarkingScheme -> SchemeCriterion -> Figure [style=invis];
    }

    PaperPreset -> Slot [label=" generates 1..* ", arrowhead=vee];
    Weights -> Slot [label=" constrains ", style=dashed, arrowhead=vee];
    Slot -> QuestionRecord [label=" maps 1:1 ", arrowhead=vee];
    QuestionRecord -> MarkingScheme [label=" 1 : 1 ", arrowhead=diamond];
    MarkingScheme -> SchemeCriterion [label=" contains 1..* ", arrowhead=diamond];
    MarkingScheme -> Figure [label=" references 0..* ", style=dashed, arrowhead=vee];
}
`;

async function renderAll() {
    const viz = await instance();
    const diagrams = [
        { name: "fig_4_1_architecture.svg", dot: DOT_FIG_4_1 },
        { name: "fig_4_2_context_diagram.svg", dot: DOT_FIG_4_2 },
        { name: "fig_5_1_dfd_level1.svg", dot: DOT_FIG_5_1 },
        { name: "fig_5_2_sequence_diagram.svg", dot: DOT_FIG_5_2 },
        { name: "fig_5_3_module_interaction.svg", dot: DOT_FIG_5_3 },
        { name: "fig_5_4_data_models.svg", dot: DOT_FIG_5_4 },
    ];

    for (const d of diagrams) {
        const svg = viz.renderString(d.dot, { format: "svg" });
        const outPath = path.join(SVG_DIR, d.name);
        fs.writeFileSync(outPath, svg, "utf8");
        console.log("Rendered SVG:", outPath);
    }
}

renderAll().catch(err => {
    console.error("Error rendering diagrams:", err);
    process.exit(1);
});
