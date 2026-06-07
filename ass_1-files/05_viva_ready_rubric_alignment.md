# Viva-Ready Explanation Aligned to Rubric (Top Marks Focus)

Use this as your speaking script and defense strategy.

## 1) 60-Second Project Pitch

"Our project, ReqGuard-AI, is a task-oriented multi-agent assistant for software requirement quality analysis. It takes natural-language requirement text, splits it into atomic statements, detects ambiguous wording, checks pairwise conflicts, and generates improved testable rewrites. We use role-specific agents with Ollama Mistral and structured outputs, so this is not a generic chatbot; it is an automated quality assurance pipeline for requirement engineering."

## 2) Rubric Mapping Strategy

## CLO-3 Completeness (35%)

What to say:

- "We defined a clear problem, user group, and measurable tasks."
- "Our architecture includes five specialized agents and complete data flow."
- "We provide input, processing logic, and structured outputs."

Evidence to show:

- Architecture figure
- Pipeline figure
- Example input/output

## CLO-2 Originality (15%)

What to say:

- "Most student projects stop at summarization or single-agent chat."
- "Our contribution is integrated ambiguity + conflict + rewrite in one multi-agent workflow."

Evidence to show:

- Gap table from literature
- Comparison slide: chatbot vs task-oriented multi-agent

## CLO-2 Individual/Team Effort (20%)

What to say:

- "Each module has defined responsibility and engineering logic."
- "We built prompt templates and structured contracts per agent."

Evidence to show:

- Module breakdown
- Agent responsibilities
- Result aggregation strategy

## CLO-1 Presentation Skills (10%)

What to do:

- Explain problem first, then method, then value
- Keep terms clear: ambiguity, conflict, rewrite, risk
- Use one running example in viva

## CLO-1 Writing Skills (10%)

What to ensure:

- Formal report tone
- Section continuity
- Correct references and figure captions

## CLO-3 Timeliness (10%)

What to ensure:

- Submit before deadline
- Include all mandatory components

## 3) Likely Viva Questions and Strong Answers

## Q1: Why is this not a chatbot?

A: "A chatbot is open-ended conversation. Our system runs deterministic task stages through specialized agents with explicit inputs/outputs and quality-focused objectives."

## Q2: Why multi-agent instead of one prompt?

A: "Decomposition improves reliability and traceability. Each agent handles one function, which reduces prompt overload and improves explainability."

## Q3: Why this topic is useful?

A: "Requirement defects are among the earliest and costliest software project risks. Early detection reduces rework, delays, and implementation ambiguity."

## Q4: What are limitations?

A: "Model outputs can vary and domain-specific language can be challenging. We mitigate via structured prompts, severity tagging, and deterministic post-processing."

## Q5: How will you extend in Task-2?

A: "We will add confidence scoring, requirement classification, and richer evaluation with curated datasets."

## 4) Demo Flow for Maximum Impact (3-5 minutes)

1. Show sample requirement text with intentional ambiguity and contradiction.
2. Show segmented requirement IDs.
3. Show ambiguity findings with severity.
4. Show detected conflict pair.
5. Show rewritten clear requirements.
6. Close with impact statement.

## 5) Final 20-Second Closing Statement

"This project operationalizes AI for a real software engineering pain-point. By combining ambiguity detection, conflict analysis, and requirement rewriting in a multi-agent pipeline, ReqGuard-AI offers practical decision support at the requirement phase where defect prevention matters most."
