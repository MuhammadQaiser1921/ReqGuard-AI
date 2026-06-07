# ReqGuard-AI: A Multi-Agent System for Ambiguity and Conflict Detection in Software Requirements

## Abstract

Software project failure is often rooted in poor requirement quality rather than implementation defects. Ambiguous, subjective, and conflicting requirements lead to misinterpretation, rework, and schedule overruns. This project proposes ReqGuard-AI, a task-oriented multi-agent assistant that performs early-stage quality assurance on natural-language software requirements. The system receives requirement text, segments it into atomic statements, detects ambiguity and contradiction patterns, and produces measurable rewrites with prioritized risk signals. The architecture is implemented as a role-based agent pipeline using Python and a large language model through Ollama (Mistral). Unlike a generic chatbot, ReqGuard-AI follows a deterministic workflow with specialized agents, structured prompts, and machine-usable outputs. The project targets requirement engineers, QA teams, project managers, and student software teams who need rapid pre-implementation validation of requirement documents. Literature-informed design decisions focus on combining ambiguity analysis and conflict detection in one integrated process, addressing a common gap where prior methods treat them separately. The expected contribution is a practical, low-cost, explainable assistant that improves requirement clarity and reduces downstream defects. This report presents project motivation, literature synthesis, architecture, methodology pipeline, and initial evaluation plan aligned with Assignment-1 objectives.

Keywords: Requirements Engineering, Multi-Agent AI, NLP, Ambiguity Detection, Conflict Detection, Requirement Quality

## 1. Introduction

Requirements engineering is the most critical phase of software development because every design, implementation, and testing decision depends on requirement correctness and clarity. A weak requirement baseline causes cumulative losses across the project lifecycle. In practice, many requirement documents contain subjective language (for example, words like fast, user-friendly, or efficient), incomplete constraints, and hidden contradictions across statements. These issues are often discovered late, when corrections are expensive.

Manual review of requirement documents is necessary but limited by reviewer fatigue, inconsistent interpretation, and time constraints. As project size grows, pairwise consistency checks become difficult to perform exhaustively. Artificial intelligence and natural language processing provide an opportunity to automate the first-pass quality review process. AI agents can quickly identify vague wording patterns, cross-check requirement statements for semantic conflict, and propose clearer rewrites.

The motivation of this project is to develop a practical and usable AI assistant for software teams that operates as a task-oriented multi-agent pipeline rather than an open conversational chatbot. The goal is to support reviewers with structured and explainable outputs that can be directly used for requirement refinement.

## 2. Project Goal and Scope

### 2.1 Goal

The primary goal is to design and implement ReqGuard-AI, a multi-agent assistant that:

1. Accepts unstructured natural-language software requirement text.
2. Segments text into atomic requirement statements.
3. Detects ambiguity and non-testable phrasing.
4. Detects conflicts and contradictions between requirement pairs.
5. Generates rewritten, clearer, and measurable requirement statements.
6. Produces a structured analysis report for decision support.

### 2.2 Target Users

1. Requirement engineers drafting Software Requirement Specification (SRS) documents.
2. QA teams conducting requirement quality reviews.
3. Project managers validating scope and consistency before implementation.
4. Student teams preparing academic software projects.

### 2.3 Scope Definition

In-scope for Assignment-1:

1. Problem definition and architecture design.
2. Literature-grounded methodology.
3. Initial working prototype pipeline using Python and Ollama Mistral.

Out-of-scope for Assignment-1:

1. Enterprise integration with ALM platforms.
2. Formal requirement traceability to code and test suites.
3. Advanced model fine-tuning and domain adaptation.

## 3. Literature Review

### 3.1 Requirement Ambiguity Analysis

Prior work in requirement quality analysis highlights lexical ambiguity, weak modifiers, and unverifiable expressions as recurring defects in SRS documents. Rule-based approaches perform well on predefined linguistic patterns but struggle with context. Machine-learning and transformer-based methods improve contextual understanding but may reduce interpretability when used as black-box classifiers. A major observation across studies is that ambiguity detection often focuses on sentence-level local signals without incorporating project-level consistency.

### 3.2 Requirement Conflict and Contradiction Detection

Conflict detection studies typically compare requirement pairs to find inconsistent constraints, opposite conditions, or incompatible performance targets. Classic approaches include logic transformation, textual entailment, and similarity-based contradiction scoring. These methods show promising accuracy on curated datasets but face scalability and domain transfer challenges. Many systems are built as offline analyzers rather than interactive assistants.

### 3.3 LLM and Agentic Approaches for Requirements Engineering

Recent literature on LLM-assisted requirements engineering shows that prompt-guided models can detect quality issues and generate rewriting suggestions with high usefulness. However, single-pass prompting often mixes tasks and produces unstable formatting. Multi-agent decomposition has emerged as a reliability strategy, where each agent handles one function such as extraction, validation, or summarization. This project adopts that principle for requirement quality analysis.

### 3.4 Identified Research Gap

Most available approaches emphasize either ambiguity detection or conflict detection, not both in a unified and explainable pipeline. Moreover, many tools provide diagnostic labels but do not produce actionable rewrites. ReqGuard-AI addresses this gap by integrating ambiguity and conflict analysis with rewrite assistance in one task-oriented multi-agent flow.

### 3.5 Baseline Paper Positioning

A baseline study from recent requirements quality literature will be used to anchor methodology comparison. The baseline is selected based on: relevance to requirement defect detection, clarity of evaluation setup, and direct applicability to practical SRS review workflows. ReqGuard-AI extends the baseline perspective by combining conflict checks and rewrite generation.

## 4. Material and Methods (Initial Phase)

### 4.1 System Overview

ReqGuard-AI follows a staged multi-agent architecture. The input is raw requirement text. The output is a structured report containing detected issues, conflict pairs, rewritten requirements, and summary statistics.

### 4.2 Agent Definitions

1. Statement Segmentation Agent
   Function: Split raw text into atomic requirement statements and assign IDs.
   Output: List of statements such as R001, R002, R003.

2. Ambiguity Detection Agent
   Function: Analyze each statement for vague and non-testable terms.
   Output: Ambiguity issues with type, severity, explanation, and rewrite hint.

3. Conflict Detection Agent
   Function: Compare statement pairs to identify contradictions and incompatible constraints.
   Output: Conflict records with conflict type, severity, explanation, and resolution hint.

4. Requirement Rewrite Agent
   Function: Rewrite each statement using ambiguity and conflict evidence.
   Output: Improved measurable requirement text.

5. Report Summary Agent
   Function: Produce an executive summary and priority guidance.
   Output: Final narrative summary plus aggregate metrics.

### 4.3 Processing Pipeline

User Input -> Preprocessing -> Segmentation -> Ambiguity Analysis (per statement) -> Conflict Analysis (pairwise) -> Aggregation -> Rewrite -> Summary -> Final Structured Report

### 4.4 Technology Stack

1. Python for application logic.
2. FastAPI for service interface.
3. Ollama API with Mistral model for language reasoning.
4. Pydantic schemas for structured I/O contracts.
5. Async orchestration for parallel agent execution.

### 4.5 Prompt Strategy

Each agent uses task-specific prompt templates with strict output schema constraints. JSON outputs are validated and normalized before aggregation. This design improves robustness compared with unconstrained natural-language generation.

### 4.6 Why This Is Not a Chatbot

ReqGuard-AI is not an open-ended conversational agent. It is a deterministic, role-based workflow where each module performs a defined analysis task. The output format is machine-usable and tied to software engineering decision support.

## 5. Expected Outputs and Evaluation Plan

### 5.1 Expected Outputs

1. Statement inventory with IDs.
2. Ambiguity issue list by severity.
3. Conflict pairs with explanations.
4. Rewritten requirement set for refinement.
5. Executive summary and statistics.

### 5.2 Evaluation Plan (Initial)

For Assignment-1, evaluation will be proposal-level and prototype-guided.

Planned criteria:

1. Detection usefulness: manual expert review of identified issues.
2. Rewrite quality: clarity and measurability assessment.
3. Conflict plausibility: reviewer agreement on contradiction findings.
4. Runtime practicality: response time on small to medium requirement sets.

Potential metrics:

1. Number of issues detected per statement.
2. Severity distribution (high, medium, low).
3. Acceptance rate of rewrite suggestions by reviewers.
4. Average analysis time per document.

## 6. Mapping with Course Learning Outcomes

CLO-1 (Describe AI concepts):
The project applies AI and NLP principles in requirements engineering context.

CLO-2 (Analyze AI techniques):
The report compares ambiguity and contradiction methods and justifies multi-agent decomposition.

CLO-3 (Develop AI models/applications):
The project implements a working agent pipeline using an LLM API and structured logic.

## 7. Rubric Alignment Strategy

1. Completeness (35%): Clear problem, architecture, methodology, and outputs.
2. Originality (15%): Integrated ambiguity + conflict + rewrite workflow in one system.
3. Team Effort (20%): Distinct modules and engineering decisions.
4. Presentation (10%): Explainable pipeline and practical demo story.
5. Writing (10%): Structured technical narrative and consistent terminology.
6. Timeliness (10%): Ready for Task-1 submission with report and baseline references.

## 8. Conclusion and Future Work

This project proposes ReqGuard-AI, a practical multi-agent AI assistant for early requirement quality assurance. By combining ambiguity detection, conflict analysis, and rewrite generation in a structured workflow, the system addresses a real software engineering pain point that directly affects project quality and cost. The approach aligns with assignment expectations by using Python, LLM APIs, and prompt-based agent logic.

Future work for Task-2 includes confidence scoring, requirement type classification, expanded evaluation datasets, and exportable traceability reports.

## References (Fill with selected papers in sample_paper_1 format)

[1] Author A, Author B, "Title related to requirement ambiguity detection," Venue, Year.
[2] Author C, Author D, "Title related to contradiction detection in specifications," Venue, Year.
[3] Author E, Author F, "LLM-based requirement engineering assistant study," Venue, Year.
[4] Author G, Author H, "Automated requirement quality assessment framework," Venue, Year.
[5] Author I, Author J, "Multi-agent LLM workflow for document analysis," Venue, Year.
[6] Baseline paper selected for comparative grounding.

Appendix suggestion: include one sample input and one sample output snapshot from the prototype.
