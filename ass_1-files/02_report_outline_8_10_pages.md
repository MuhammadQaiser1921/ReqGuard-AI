# 8-10 Page Report Outline (Section-by-Section)

This outline is designed to match Assignment-1 requirements exactly and score high on completeness, originality, and presentation.

## Suggested Page Distribution

1. Title + Abstract: 0.5 page
2. Introduction: 1.0-1.25 pages
3. Project Goal and Scope: 0.75 page
4. Literature Review: 2.0-2.5 pages
5. Material and Methods (Initial Phase): 2.0-2.25 pages
6. Expected Output and Evaluation Plan: 0.75 page
7. Conclusion and Future Work: 0.5 page
8. References: 1.0-1.25 pages

Total: about 8.5-10 pages

## 1) Title, Team, Abstract

### Must include

- Final project title
- Student names / roll numbers / section
- 150-220 word abstract

### Abstract structure

- Problem in current requirement engineering
- Proposed multi-agent AI solution
- Core pipeline in one sentence
- Expected impact (better clarity, fewer defects, less rework)

## 2) Introduction

### Paragraph 1: Background

- Requirement quality as foundation of software success
- Real cost of ambiguous/contradictory requirements

### Paragraph 2: Problem significance

- How ambiguity leads to misinterpretation
- How conflicts cause rework and timeline delays

### Paragraph 3: Why AI/NLP

- Natural language requirements are unstructured
- Manual review is slow and inconsistent
- AI agents can perform fast first-pass quality checks

### Paragraph 4: Motivation

- Need a practical, low-cost assistant for students/teams
- Alignment with modern AI-agent workflows

## 3) Project Goal and Scope

### 3.1 Objective

Develop a task-oriented multi-agent AI assistant to:

- Segment requirement text
- Detect ambiguity
- Detect pairwise conflicts
- Suggest clear rewrites
- Return structured report

### 3.2 Target users

- Requirement engineers
- QA analysts
- Project managers
- Student development teams

### 3.3 In-scope vs out-of-scope

In-scope:

- Text-based requirement analysis
- Ambiguity/conflict checks
- Suggestive rewriting

Out-of-scope for Task-1:

- Full deployment pipeline
- Requirement traceability with external tools
- Formal verification engines

## 4) Literature Review

### 4.1 Theme A: Requirement quality and ambiguity detection

- Methods used in past work
- Common ambiguity taxonomies
- Gaps in automation and scalability

### 4.2 Theme B: Contradiction/conflict detection in specifications

- Pairwise textual contradiction techniques
- Rule-based vs ML/LLM methods
- Limitations for domain-specific statements

### 4.3 Theme C: LLM and agentic workflows for RE

- Prompt-based analysis methods
- Multi-agent decomposition benefits
- Reliability concerns (hallucination, format consistency)

### 4.4 Gap summary table (recommended)

Columns:

- Paper
- Problem addressed
- Method
- Dataset/context
- Limitation
- How your project addresses that gap

## 5) Material and Methods (Initial Phase)

### 5.1 System overview

Describe architecture as a multi-agent pipeline, not chatbot.

### 5.2 Agent modules

- Agent-1: Statement Segmentation
- Agent-2: Ambiguity Detection
- Agent-3: Conflict Detection
- Agent-4: Requirement Rewrite
- Agent-5: Executive Report Generator

### 5.3 Data flow

User Input -> Preprocessing -> Agent execution -> Consolidation -> Structured Output

### 5.4 LLM integration

- Ollama local model (Mistral)
- Prompt templates per agent role
- JSON-structured outputs

### 5.5 Initial implementation stack

- Python
- FastAPI
- Pydantic schemas
- Async orchestration

## 6) Expected Output and Evaluation Plan

### 6.1 Output artifacts

- Ambiguity issue list with severity
- Conflict pairs with explanation
- Improved rewritten requirements
- Summary statistics and executive paragraph

### 6.2 Evaluation dimensions (Task-1 planned)

- Precision of issue detection (manual spot-check)
- Clarity improvement of rewritten statements
- Runtime for small requirement sets

### 6.3 Example metrics (proposal level)

- Number of issues detected per requirement
- High/medium/low severity distribution
- Average response time per document

## 7) Conclusion and Future Work

- Summarize value proposition
- Emphasize early-phase defect prevention
- Mention Task-2 extension plan:
  - confidence scoring
  - requirement categorization
  - export/reporting

## 8) References

- Use consistent citation style required by your sample paper
- Prefer recent papers (last 5 years) plus 2-3 foundational works
- Include at least one baseline paper in detail

## Quality Checklist Before Submission

- Every required section exists
- Architecture figure included and explained
- Literature gaps clearly tied to your design
- Goal and tasks are specific and measurable
- Writing is formal, concise, and technical
