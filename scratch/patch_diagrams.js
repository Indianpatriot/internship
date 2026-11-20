const fs = require("fs");

let code = fs.readFileSync("scratch/generate_graphviz_diagrams.js", "utf8");

const NEW_FIG_5_4 = `const DOT_FIG_5_4 = \`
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
            label="{ PaperPreset | + name: str\\\\l+ units: list[UnitPlan]\\\\l+ has_choice: bool\\\\l+ attempt_marks: int\\\\l+ generated_marks: int\\\\l }",
            fillcolor="#EBF8FF", color="#3182CE", width=2.6
        ];
        Weights [
            label="{ Weights (TypedDict) | + bt: dict[str, float]\\\\l+ co: dict[str, float]\\\\l }",
            fillcolor="#E6FFFA", color="#319795", width=2.0
        ];
        Slot [
            label="{ Slot (TypedDict) | + unit: int\\\\l+ question_no: int\\\\l+ sub_index: int | str\\\\l+ co: str (e.g. CO1)\\\\l+ level: str (L1-L6)\\\\l+ marks: int\\\\l+ alternative_group: Optional[str]\\\\l+ kd: str (KnowledgeDimension)\\\\l }",
            fillcolor="#FAF5FF", color="#805AD5", width=3.0
        ];
        PaperPreset -> Weights -> Slot [style=invis];
    }

    {
        rank=same;
        QuestionRecord [
            label="{ QuestionRecord (TypedDict) | + id: str (e.g. 1(a))\\\\l+ question: str\\\\l+ answer: str\\\\l+ answer_alternatives: list[str]\\\\l+ level: str (L1-L6)\\\\l+ co: str (CO1-CO6)\\\\l+ marks: int\\\\l+ book_id: str\\\\l+ chapter: str | int\\\\l+ valid: bool\\\\l+ marking_scheme: MarkingScheme\\\\l }",
            fillcolor="#F0FFF4", color="#38A169", width=2.7
        ];
        MarkingScheme [
            label="{ MarkingScheme (TypedDict) | + total_marks: int | float\\\\l+ criteria: list[SchemeCriterion]\\\\l+ notes: Optional[str]\\\\l+ is_fallback: bool\\\\l+ reference_figures: list[Figure]\\\\l+ diagram_fallback: Optional[str]\\\\l }",
            fillcolor="#FEFCBF", color="#B7791F", width=2.6
        ];
        SchemeCriterion [
            label="{ SchemeCriterion (TypedDict) | + no: int\\\\l+ criterion: str\\\\l+ expected: str\\\\l+ marks: int | float\\\\l+ kind: str\\\\l+ reason: str\\\\l+ partial_credit: Optional[str]\\\\l+ diagram_fallback: Optional[str]\\\\l }",
            fillcolor="#FFF5F5", color="#E53E3E", width=2.5
        ];
        Figure [
            label="{ Figure (TypedDict) | + figure_id: str\\\\l+ book_id: str\\\\l+ page: int\\\\l+ bbox: tuple[float, 4]\\\\l+ image_path: str\\\\l+ caption: str\\\\l }",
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
\`;`;

code = code.replace(/const DOT_FIG_5_4 = `[\s\S]*?`;/, NEW_FIG_5_4);
fs.writeFileSync("scratch/generate_graphviz_diagrams.js", code, "utf8");
console.log("Patched generate_graphviz_diagrams.js");
