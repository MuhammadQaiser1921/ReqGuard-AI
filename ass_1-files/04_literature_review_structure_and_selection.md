# Literature Review Structure + Paper Selection Criteria

## A) Review Structure (Recommended)

## 1. Opening Paragraph (5-8 lines)

- Define requirement quality analysis
- Introduce ambiguity and conflict as major defect sources
- State why AI/NLP methods are increasingly used

## 2. Clustered Review by Theme

### Theme-1: Ambiguity Detection in Requirements

Discuss:

- lexical ambiguity
- subjective expressions
- unverifiable adjectives
- weak quantifiers (e.g., "quick", "efficient", "user-friendly")

What to extract from each paper:

- detection approach
- ambiguity categories
- evaluation method
- practical limitations

### Theme-2: Conflict/Contradiction Detection

Discuss:

- pairwise requirement comparison
- contradiction logic in textual specs
- semantic inconsistency detection

What to extract:

- conflict taxonomy
- precision/recall tradeoffs
- scaling limitations for many requirements

### Theme-3: LLM and Agentic Methods in RE

Discuss:

- prompt-based requirement review
- role-based multi-agent decomposition
- reliability concerns (hallucination, consistency)

What to extract:

- why multi-agent is better than single-pass generation
- JSON/structured output strategies
- prompt engineering lessons

## 3. Critical Synthesis (Most Important)

Write a concise comparative analysis:

- what existing methods solve well
- what remains unsolved
- where your project contributes

## 4. Gap Statement (explicit)

Example style:
"Existing studies either focus on ambiguity or conflict detection in isolation, while practical requirement review needs an integrated and explainable pipeline. This project addresses that gap through a task-oriented multi-agent architecture that combines detection and rewrite assistance."

## 5. Baseline Paper Positioning

Include one paper as baseline and state:

- why selected
- what method you adopt/adapt
- what limitation you improve

## B) Paper Selection Criteria (Scoring Method)

Use this filter to choose strong papers quickly.

## Mandatory filters

1. Relevance to your exact topic (requirements, ambiguity, conflict, NLP/LLM)
2. Recency (prefer 2020-2026, keep 2-3 classic foundational papers)
3. Method clarity (clear pipeline, not vague claims)
4. Evaluation transparency (datasets/metrics/case studies)
5. Credible venue (IEEE, ACM, Springer, Elsevier, arXiv with caution)

## Quality score (out of 10)

- Topic fit: 0-3
- Method rigor: 0-2
- Evaluation quality: 0-2
- Recency: 0-1
- Practical usefulness for your design: 0-2

Select papers scoring >=7.

## Recommended count

- Total papers in review: 10-16
- Deeply discussed core papers: 6-8
- Baseline paper: 1 primary

## C) Suggested Table Template

Use this in report body or appendix.

Columns:

- Ref
- Year
- Problem focus
- Method
- Dataset/context
- Metrics
- Limitation
- Relevance to ReqGuard-AI

## D) Common Mistakes to Avoid

- Only summarizing papers without comparison
- Using too many old papers
- No explicit research gap
- No link between literature and your architecture decisions
