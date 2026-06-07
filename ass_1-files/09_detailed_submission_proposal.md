# ReqGuard-AI: A Multi-Agent System for Ambiguity and Conflict Detection in Software Requirements

## Assignment-1 Submission Proposal (Detailed Version)

Course: Artificial Intelligence  
Department: Software Engineering    
Institution: University of Engineering and Technology, Taxila  
Instructor: Dr. Kanwal Yousaf  
Project Module: Assignment-1 (Proposal and Literature Survey)

---

## 1. Executive Summary

Software projects often fail not because engineers cannot code, but because teams start coding from weak requirements. Ambiguous and conflicting requirements create interpretation mismatch among stakeholders, which later causes scope drift, defects, and expensive rework. The proposed project, ReqGuard-AI, is a task-oriented multi-agent AI assistant that performs early requirement quality analysis on unstructured text. The system detects ambiguous language, identifies inter-requirement conflicts, and generates improved, measurable requirement rewrites.

The architecture is intentionally multi-agent rather than chatbot-style. Each agent is specialized for a single role: requirement segmentation, ambiguity detection, conflict detection, rewriting, and report summarization. The system is built in Python and uses prompt templates with Ollama Mistral for language reasoning. Outputs are structured in machine-usable JSON for traceable review.

This proposal aligns with Assignment-1 expectations by providing: project selection, project goal, problem motivation, literature review direction, initial material and methods, and references strategy. The proposal is scoped for practical completion, high academic quality, and strong viva defense.

---

## 2. Project Selection

### 2.1 Selected Domain

Software Engineering and Programming.

### 2.2 Selected Sub-Topic

Software requirements analysis agent that extracts:

1. Ambiguity in requirement statements.
2. Conflicts between requirement statements.
3. Improved rewritten requirements.

### 2.3 Project Title

ReqGuard-AI: A Multi-Agent System for Ambiguity and Conflict Detection in Software Requirements.

### 2.4 Why This Topic Is a Strong Choice

1. High real-world relevance: requirement quality directly affects project success.
2. Clear AI/NLP fit: requirements are unstructured natural language.
3. High originality within student projects: integrated ambiguity + conflict + rewrite in one pipeline.
4. Feasible implementation: can be built with Python, prompt templates, and LLM API.
5. Strong presentation value: easy to demonstrate with before/after requirement quality.

---

## 3. Project Goal

### 3.1 Primary Objective

Design and develop a task-oriented multi-agent AI assistant that accepts natural-language software requirements and returns a structured quality report containing ambiguity issues, conflict issues, and rewritten improved requirements.

### 3.2 Specific Goals

1. Convert raw requirement text into atomic requirement statements.
2. Detect vague, subjective, and non-testable terms with severity labels.
3. Detect contradiction and incompatibility between requirement pairs.
4. Produce clearer and measurable rewrites for each requirement.
5. Generate concise executive summary and quality statistics.

### 3.3 Target Users

1. Requirement engineers preparing SRS documents.
2. QA analysts performing requirement quality review.
3. Project managers validating scope consistency.
4. Student teams preparing software project documentation.

### 3.4 Expected Practical Benefit

1. Reduce early requirement defects.
2. Improve clarity before design and implementation.
3. Reduce rework and misunderstandings in later stages.
4. Provide structured decision support for review meetings.

---

## 4. Problem Background and Motivation (Introduction)

Requirements engineering is the foundation of successful software development. If the requirement baseline is unclear, every downstream phase inherits that uncertainty. In practical settings, requirement documents often contain terms such as fast, user-friendly, robust, secure, and efficient without measurable criteria. These terms are easy to write but difficult to test.

In addition, requirement sets may include hidden conflicts. For example, one statement may demand strict security controls while another requires frictionless access with no delay. Such contradictions are commonly discovered during development or testing, when correction cost is high.

Manual requirement review is still essential but suffers from:

1. Human inconsistency in interpretation.
2. Limited time for pairwise conflict checks.
3. Difficulty scaling for large requirement sets.

AI and NLP offer a practical way to automate first-pass requirement quality analysis. A multi-agent approach further improves reliability by decomposing the task into role-specific modules, each with clear input-output contracts.

This project is motivated by the need for a practical assistant that does not replace human reviewers but augments them with rapid, structured analysis and rewrite recommendations.

---

## 5. Detailed Problem Statement

Given unstructured natural-language software requirements, the system must automatically:

1. Segment text into individually analyzable requirement statements.
2. Detect ambiguous and non-verifiable expressions.
3. Detect semantic conflicts between statements.
4. Produce improved requirement rewrites that are more measurable and testable.
5. Return a structured report that supports stakeholder decision-making.

The challenge is not simple text generation. The challenge is consistent, explainable quality analysis that combines multiple reasoning stages while keeping outputs actionable and traceable.

---

## 6. Proposed Solution Overview

ReqGuard-AI is a multi-agent requirement quality pipeline where each agent performs a focused role:

1. Statement Segmentation Agent.
2. Ambiguity Detection Agent.
3. Conflict Detection Agent.
4. Requirement Rewrite Agent.
5. Executive Summary Agent.

An orchestrator controls workflow, combines outputs, and builds final report objects.

This architecture is superior to single-prompt approaches because it:

1. Reduces prompt overload.
2. Improves explainability of each decision stage.
3. Supports easier debugging and future extension.
4. Produces cleaner structured output.

---

## 7. Literature Review Plan (Detailed)

### 7.1 Review Objectives

The literature review will answer:

1. What methods are used for requirement ambiguity detection?
2. What methods are used for contradiction/conflict detection?
3. How are LLMs and agentic workflows currently used in requirements engineering?
4. What limitations remain in current studies?

### 7.2 Review Themes

Theme A: Ambiguity Detection in Requirements  
Theme B: Conflict/Contradiction Detection in Requirements  
Theme C: LLM and Multi-Agent Methods for Technical Document Analysis

### 7.3 Inclusion Criteria

1. Published in credible sources (IEEE, ACM, Springer, Elsevier, reputable conferences, quality preprints with clear methodology).
2. Direct relevance to requirement quality, technical NLP, or contradiction detection.
3. Published primarily in recent years (2020 onward), with selected foundational older works.
4. Contains method details and evaluation discussion.

### 7.4 Exclusion Criteria

1. Generic sentiment/chatbot papers with no requirement engineering relevance.
2. Papers lacking method transparency.
3. Non-technical opinion articles.

### 7.5 Planned Review Output Artifacts

1. Comparative table of methods and limitations.
2. Gap mapping table linking literature limitations to project design choices.
3. Selected baseline paper summary with rationale.

### 7.6 Expected Gap Statement

Current work often isolates ambiguity and conflict analysis. Few practical systems provide an integrated multi-agent pipeline that detects both and generates actionable rewrites in one workflow.

---

## 8. Material and Methods (Initial Phase)

### 8.1 Methodology Pipeline

Input Requirement Text -> Preprocessing -> Statement Segmentation -> Ambiguity Analysis -> Conflict Analysis -> Rewrite Generation -> Report Synthesis -> Structured Output.

### 8.2 System Modules

#### Module 1: Input and Normalization

1. Accept raw requirement text.
2. Remove obvious formatting artifacts.
3. Prepare text for segmentation.

#### Module 2: Statement Segmentation Agent

1. Split input into atomic statements.
2. Assign IDs (R001, R002, ...).
3. Preserve statement text for traceability.

#### Module 3: Ambiguity Detection Agent

1. Inspect each statement for vague terms.
2. Label issue type and severity.
3. Explain why term is ambiguous.
4. Suggest concrete rewrite guidance.

#### Module 4: Conflict Detection Agent

1. Perform pairwise statement checks.
2. Identify contradiction or incompatibility.
3. Assign conflict type and severity.
4. Suggest resolution direction.

#### Module 5: Requirement Rewrite Agent

1. Rewrite each statement using issue evidence.
2. Improve measurability and testability.
3. Keep intent aligned with original requirement.

#### Module 6: Summary Agent

1. Aggregate total statements and issue counts.
2. Generate concise risk-priority summary.
3. Highlight where human review should focus first.

### 8.3 LLM and Prompting Approach

1. Model runtime: Ollama (local inference).
2. Model: Mistral.
3. Prompt strategy: role-specific templates.
4. Output style: strict structured JSON.
5. Parsing and validation: schema-driven checks.

### 8.4 Initial Technical Stack

1. Python.
2. FastAPI service layer.
3. Pydantic for structured schemas.
4. Async orchestration for parallel agent steps.

### 8.5 Why Multi-Agent and Not Basic Chatbot

1. Task decomposition ensures clarity of responsibilities.
2. Workflow is deterministic and auditable.
3. Outputs are structured for engineering use.
4. Better alignment with requirement quality assurance use-case.

---

## 9. Expected Input and Output Design

### 9.1 Input

Natural language software requirements, for example:

1. Bullet points from SRS.
2. Paragraph-style requirement descriptions.
3. User stories with constraints.

### 9.2 Output

1. Statement list with IDs.
2. Ambiguity issue list with severity.
3. Conflict pairs with explanation.
4. Rewritten requirements.
5. Executive summary and statistics.

### 9.3 Output Example Fields

1. statement_id
2. issue_type
3. severity
4. explanation
5. suggested_rewrite
6. conflict_type
7. resolution_suggestion

---

## 10. Evaluation Plan (Proposal Stage)

### 10.1 Evaluation Questions

1. Are detected issues practically useful to reviewers?
2. Are rewrite suggestions clearer and more testable?
3. Are conflict detections reasonable and actionable?

### 10.2 Planned Evaluation Method

1. Select sample requirement sets from academic/project contexts.
2. Run ReqGuard-AI analysis.
3. Conduct manual expert-style review of outputs.
4. Compare original versus rewritten requirements.

### 10.3 Candidate Metrics

1. Ambiguity issues per statement.
2. Conflict count per requirement set.
3. Severity distribution profile.
4. Reviewer acceptance rate of rewrites.
5. Average processing time per document.

### 10.4 Evaluation Constraints

1. Ground-truth labeling may be limited.
2. Domain specificity can affect model confidence.
3. Human review remains required for final approval.

---

## 11. Risk Analysis and Mitigation

### Risk 1: LLM output inconsistency

Mitigation:

1. Role-specific prompts.
2. Low-temperature settings.
3. Schema validation and output normalization.

### Risk 2: High pairwise conflict complexity for large inputs

Mitigation:

1. Pair limit configuration.
2. Heuristic pre-filtering in later extension.

### Risk 3: Domain-specific terminology confusion

Mitigation:

1. Domain context input field.
2. Human-in-the-loop review recommendations.

### Risk 4: Over-reliance on generated rewrites

Mitigation:

1. Present rewrites as suggestions, not automatic truth.
2. Keep traceability to original statement IDs.

---

## 12. Ethical and Practical Considerations

1. The tool is advisory and does not replace professional judgment.
2. Outputs should be reviewed by domain stakeholders before final SRS approval.
3. Local inference via Ollama supports better privacy for sensitive project text.
4. Bias and hallucination risks are acknowledged and reduced through structured workflows.

---

## 13. Project Planning and Timeline

### Week 1-2

1. Finalize problem scope.
2. Complete literature collection and screening.
3. Define baseline paper and review matrix.

### Week 3-4

1. Finalize architecture and agent responsibilities.
2. Prepare prompts and schema contracts.
3. Build prototype orchestration flow.

### Week 5-6

1. Conduct sample evaluations.
2. Refine prompts and output quality.
3. Prepare report figures and tables.

### Week 7-8

1. Finalize Assignment-1 proposal document.
2. Prepare viva slides and speaking script.
3. Validate rubric alignment and submission checklist.

---

## 14. CLO and Rubric Alignment

### CLO-1 (Describe AI concepts)

Demonstrates AI and NLP concepts in requirement quality analysis.

### CLO-2 (Analyze AI techniques)

Compares literature approaches and justifies multi-agent design decisions.

### CLO-3 (Develop AI applications)

Implements and documents a functioning pipeline with prompt-driven decision logic.

### Rubric Mapping

1. Completeness: full problem-to-method-to-output mapping.
2. Originality: integrated ambiguity + conflict + rewrite pipeline.
3. Team effort: modular architecture and clear engineering choices.
4. Presentation: easy-to-follow workflow with practical demo story.
5. Writing: structured and formal technical narrative.
6. Timeliness: milestones and submission checklist included.

---

## 15. Submission Checklist (Assignment-1)

1. Project title finalized.
2. Objective and scope clearly stated.
3. Introduction and motivation complete.
4. Literature review with comparison and gap analysis included.
5. Material and methods with architecture and pipeline included.
6. Baseline paper identified and discussed.
7. References formatted per required template.
8. Report length adjusted to 8-10 pages in sample format.

---

## 16. Conclusion

ReqGuard-AI addresses a practical and high-impact software engineering problem: low-quality requirements. The proposed multi-agent architecture offers a clear, explainable, and feasible approach for detecting ambiguity and conflicts while generating better requirement statements. The project strongly satisfies Assignment-1 requirements by combining a well-defined objective, literature-grounded design, and a concrete methodology pipeline using Python and LLM prompting.

This proposal positions the team for strong performance in completeness, originality, and technical presentation, while remaining realistic for semester execution.

---

## 17. Reference Template Section (To Fill with Final Papers)

Use your required citation format from sample_paper_1.

[1] Author(s), "Paper title on requirement ambiguity detection," Venue, Year.  
[2] Author(s), "Paper title on contradiction detection in requirement text," Venue, Year.  
[3] Author(s), "Paper title on LLM support for requirements engineering," Venue, Year.  
[4] Author(s), "Paper title on automated requirement quality metrics," Venue, Year.  
[5] Baseline paper selected for your project and detailed comparison.

---

## Appendix A: Suggested Figures to Include in Final Report

1. Figure 1: Multi-agent system architecture.
2. Figure 2: End-to-end methodology pipeline.
3. Figure 3: Literature gap mapping table or flow chart.

## Appendix B: Suggested Tables

1. Table 1: Literature comparison matrix.
2. Table 2: Agent responsibilities and outputs.
3. Table 3: Risk and mitigation summary.
4. Table 4: Rubric alignment evidence map.
