# Architecture Diagram Content (Ready to Draw)

Use this exact content to draw Fig-1 (System Architecture) and Fig-2 (Methodology Pipeline) in your report.

## Figure-1: System Architecture (Block Diagram)

## Layer A: User Interaction Layer

- Input: Requirement document text (SRS paragraph, bullets, user stories)
- Interface: API request or text input module

## Layer B: Orchestration Layer

- Pipeline Controller
- Task Router
- Result Aggregator
- Error/Retry Handler

## Layer C: Specialized Agent Layer

1. Statement Segmentation Agent
   - Splits raw text into atomic requirements
   - Assigns unique IDs (R001, R002, ...)

2. Ambiguity Detection Agent
   - Detects vague/non-testable/subjective terms
   - Assigns severity + explanation

3. Conflict Detection Agent
   - Runs pairwise requirement comparison
   - Detects contradictions and incompatible constraints

4. Requirement Rewrite Agent
   - Generates clear, measurable, testable rewrites

5. Summary Agent
   - Produces executive report and risk priority notes

## Layer D: LLM and Prompt Layer

- Ollama Runtime
- Mistral model
- Prompt templates per agent role
- Structured JSON output constraints

## Layer E: Output Layer

- Issue list (ambiguities)
- Conflict matrix/pairs
- Improved requirement set
- Summary statistics and recommendations

## Figure-2: Methodology Pipeline (Flowchart)

Start
-> Collect requirement text input
-> Preprocess and normalize text
-> Segment into requirement statements
-> For each statement: run ambiguity analysis
-> For each statement pair: run conflict analysis
-> Aggregate all issues
-> Rewrite requirements using detected issues
-> Generate final summary report
-> Return structured output
End

## Diagram Annotation Tips (for better marks)

- Label arrows with data artifacts:
  - "raw text"
  - "statement list"
  - "ambiguity issues"
  - "conflict issues"
  - "rewritten requirements"
  - "final report"
- Show that this is multi-agent (parallel analysis branches)
- Mention deterministic post-processing after LLM calls

## Ready-to-Use Caption Text

### Figure-1 Caption

Proposed multi-agent architecture for automated software requirement quality analysis using role-specific AI agents and local LLM inference.

### Figure-2 Caption

End-to-end methodology pipeline showing requirement ingestion, ambiguity and conflict analysis, requirement rewriting, and structured report generation.
