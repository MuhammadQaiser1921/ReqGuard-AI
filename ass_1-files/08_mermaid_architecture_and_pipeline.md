# Mermaid Diagrams (Ready to Paste)

## Figure-1: System Architecture

```mermaid
flowchart LR
    U[User Requirement Text] --> API[Input/API Layer]
    API --> ORCH[Pipeline Orchestrator]

    ORCH --> A1[Agent-1 Statement Segmentation]
    A1 --> STMT[Statement List R001..Rn]

    STMT --> A2[Agent-2 Ambiguity Detection]
    STMT --> A3[Agent-3 Conflict Detection]

    A2 --> AMB[Ambiguity Issues]
    A3 --> CON[Conflict Issues]

    AMB --> A4[Agent-4 Requirement Rewrite]
    CON --> A4
    STMT --> A4

    A4 --> REW[Improved Requirements]

    AMB --> A5[Agent-5 Executive Summary]
    CON --> A5
    REW --> A5

    A5 --> OUT[Structured Final Report]

    subgraph LLM[LLM Layer]
        OLL[Ollama Runtime]
        MIS[Mistral Model]
        PRM[Prompt Templates + JSON Contracts]
        OLL --> MIS
        PRM --> MIS
    end

    A2 -.uses.-> LLM
    A3 -.uses.-> LLM
    A4 -.uses.-> LLM
    A5 -.uses.-> LLM
```

## Figure-2: Methodology Pipeline

```mermaid
flowchart TD
    S([Start]) --> I[Collect requirement text input]
    I --> P[Preprocess and normalize text]
    P --> G[Segment into atomic requirements]

    G --> B1[Run ambiguity analysis for each statement]
    G --> B2[Run pairwise conflict analysis]

    B1 --> AGG[Aggregate detected issues]
    B2 --> AGG

    AGG --> RW[Rewrite requirements to measurable form]
    RW --> SUM[Generate executive summary and stats]
    SUM --> RPT[Return structured analysis report]
    RPT --> E([End])
```

## Figure-3: Assignment Mapping Snapshot

```mermaid
flowchart LR
    A[Assignment Requirement] --> B[Task-Oriented AI Agent]
    B --> C[Multi-Agent Design]
    C --> D[Python + LLM API + Prompt Templates]
    D --> E[Meaningful Structured Output]
    E --> F[Proposal Sections: Intro + Literature + Methods + References]
```

## Usage Notes

1. Paste these blocks into Markdown viewers that support Mermaid.
2. If your report tool does not support Mermaid, redraw the same boxes/arrows in PowerPoint or draw.io.
3. Keep figure captions:
   - Figure-1: Proposed multi-agent architecture.
   - Figure-2: End-to-end methodology pipeline.
   - Figure-3: Assignment compliance mapping.
