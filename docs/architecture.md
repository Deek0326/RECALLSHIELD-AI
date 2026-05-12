# RecallShield AI Architecture

```mermaid
flowchart LR
    A[Manufacturing + quality data] --> B[Snowflake tables]
    C[Complaints, deviations, CAPA text] --> D[Cortex signal extraction]
    D --> E[CORTEX_QUALITY_SIGNALS]
    B --> F[VW_LOT_RECALL_RISK_FEATURES]
    E --> F
    F --> G[Snowflake ML recall-risk model]
    G --> H[LOT_RECALL_RISK_SCORES]
    C --> I[Evidence search]
    H --> J[AI_COMPLETE QA brief]
    I --> J
    J --> K[Streamlit QA dashboard]
    K --> L[QA decision log]
```

## Core Idea

Snowflake ML predicts 90-day recall or serious quality event risk. Cortex turns unstructured quality text into structured ML signals, while trial-friendly SQL search retrieves evidence for investigation briefs.

## Human Review

RecallShield AI is decision support. QA/regulatory users review the evidence, approve containment actions, and own final decisions.
