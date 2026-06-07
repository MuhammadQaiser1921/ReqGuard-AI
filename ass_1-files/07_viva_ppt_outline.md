# Viva PPT Outline (Slide-by-Slide)

Use this structure for a 10-12 slide presentation (8-10 minutes).

## Slide 1: Title Slide

- Project: ReqGuard-AI
- Subtitle: Multi-Agent Ambiguity and Conflict Detection in Software Requirements
- Team details and instructor/course

## Slide 2: Problem Statement

- Requirement defects are expensive and frequent
- Ambiguity causes misinterpretation
- Contradictions cause rework and delays
- Need for automated first-pass quality assurance

## Slide 3: Why Existing Practice Is Not Enough

- Manual review is slow and inconsistent
- Single-pass tools miss cross-statement conflicts
- Chatbot-style tools are unstructured for engineering decisions

## Slide 4: Proposed Solution

- Task-oriented multi-agent assistant
- Input: natural language requirements
- Output: issues, conflict pairs, rewrites, summary
- Not a chatbot, but a workflow engine

## Slide 5: Architecture Diagram (Figure-1)

- Show 5 agents
- Show orchestration and aggregation layer
- Show Ollama Mistral + prompt templates
- Show structured output artifacts

## Slide 6: Methodology Pipeline (Figure-2)

- Input and preprocessing
- Segmentation
- Ambiguity branch and conflict branch
- Rewrite and summary generation
- Final report

## Slide 7: Literature Review Highlights

- Theme A: ambiguity detection
- Theme B: conflict detection
- Theme C: LLM/multi-agent methods
- Gap: integrated, actionable pipeline missing

## Slide 8: Initial Prototype Implementation

- Python + FastAPI + Ollama Mistral
- Agent modules and responsibilities
- Example response schema

## Slide 9: Sample Case (Demo Snapshot)

- Input sample requirements (3-6 lines)
- Detected ambiguity examples
- Detected contradiction example
- Rewritten statement sample

## Slide 10: Rubric Alignment

- Completeness: full pipeline and report mapping
- Originality: integrated ambiguity + conflict + rewrite
- Team effort: modular role-based agents
- Presentation/writing readiness

## Slide 11: Limitations and Risk Mitigation

- LLM variability
- Domain terminology challenge
- Mitigation: structured prompts, validation, severity tags

## Slide 12: Conclusion and Task-2 Plan

- Project value summary
- Planned extensions: confidence scoring, classification, richer evaluation
- Thank you / Q&A

## Speaker Notes (Short)

1. Keep focus on problem-solving impact, not only tools.
2. Repeatedly emphasize: "multi-agent task pipeline, not chatbot".
3. Use one consistent example across problem, method, and output slides.
4. End with measurable benefit: earlier defect prevention and clearer implementation handoff.
