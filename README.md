# Support Triage Agent

## What Is This?

A terminal-based multi-domain support triage agent built for the HackerRank Orchestrate challenge. It processes incoming support tickets, classifies them by domain and request type, retrieves relevant support documentation, decides whether to reply or escalate, generates grounded responses, and writes an official predictions CSV — all without external APIs, live web access, or LLM dependency.

The agent handles three distinct support domains:
- **HackerRank** — assessments, candidates, recruiters, coding tests, interviews
- **Claude** — API, workspaces, subscriptions, console, artifacts
- **Visa** — cards, transactions, fraud, merchants, disputes

## Quick Start

```powershell
.\run.ps1
```

Or manually:

```bash
python code/main.py --tickets support_issues/support_tickets.csv --corpus data --output output.csv --log run_log.txt --show
```

Requirements: Python 3.11+. No external dependencies — only the Python standard library.

## System Architecture

```mermaid
flowchart TD
    A[Support Ticket CSV] --> B[Load Tickets]
    B --> C[Load and Chunk Corpus]
    C --> D[BM25 Retrieval - Top 4]
    D --> E[Initial Classification]
    E --> F[BM25 Retrieval - Top 12 with Domain Bias]
    F --> G[Refined Classification]
    G --> H[Domain Lock - Filter to Classified Domain]
    H --> I[Final Classification]
    I --> J[Escalation Safety Check]
    J --> K{Decision: Reply or Escalate?}
    K -->|Reply| L[Generate Grounded Reply]
    K -->|Escalate| M[Generate Escalation Response]
    L --> N[Write output.csv and Transcript]
    M --> N

    style D fill:#1a1a2e,color:#fff
    style E fill:#16213e,color:#fff
    style J fill:#0f3460,color:#fff
    style K fill:#e94560,color:#fff
    style L fill:#533483,color:#fff
    style M fill:#1b1b2f,color:#fff
```

### Pipeline Sequence

```mermaid
sequenceDiagram
    participant T as Ticket
    participant P as TriagePipeline
    participant R as Retriever (BM25)
    participant C as Classifier
    participant E as Escalation
    participant Res as Responder

    T->>P: text, ticket_id
    P->>R: search(text, top_k=4)
    R-->>P: top 4 RetrievalHit
    P->>C: classify(text, hits)
    C-->>P: Classification
    P->>R: search(text, top_k=12, preferred_domain)
    R-->>P: top 12 RetrievalHit
    P->>C: classify(text, hits)
    C-->>P: Refined Classification
    P->>P: _domain_locked_hits(hits, domain, 4)
    P->>C: classify(text, final_hits)
    C-->>P: Final Classification
    P->>E: decide(text, classification, hits, min_score)
    E-->>P: Decision
    P->>Res: generate_response(text, classification, decision, hits)
    Res-->>P: response string
    P-->>T: TriageResult
```

## Why Deterministic?

Most support automation pipelines reach for LLMs. This project takes a deliberate deterministic-first approach — every decision is rule-driven and fully explainable.

### Deterministic vs LLM-based

| Aspect | Deterministic | LLM-based |
|--------|--------------|-----------|
| **Explainability** | Every decision traced to a rule | Black box, hard to audit |
| **Reproducibility** | Same input → same output, every time | Non-deterministic even with temperature=0 |
| **Safety** | Hard rules prevent hallucination | LLM may hallucinate policies |
| **Speed** | BM25 search is fast on indexed corpus | API call latency, token costs |
| **Cost** | Free, no API calls | Per-token API costs at scale |
| **Domain Lock** | Explicit filtering on classified domain | Needs prompt engineering |
| **Judge Interview** | Explain each component clearly | Hard to explain internals |

### Where Determinism Lives

1. **Retrieval** — BM25 with explicit IDF weighting and domain boost factor
2. **Classification** — Keyword set intersection against domain/request/product maps
3. **Escalation** — Hard regex patterns against ticket text (sensitive keywords, fraud, credentials, etc.)
4. **Response** — Template-based response generation from retrieved evidence only
5. **Domain lock** — Explicit filtering of chunks to classified domain before final response

The system is a RAG pipeline without the G — it retrieves but generates deterministically.

### Accepted Trade-offs

- Cannot paraphrase or understand natural language nuance beyond keyword matching
- Response quality bounded by what the retrieved text contains
- Classification accuracy depends on keyword coverage in the maps
- Cannot generalize to unseen phrasing or novel requests

## File Structure

```
New project/
├── data/                              # Provided support corpus
│   ├── hackerrank/                   # HackerRank support docs
│   ├── claude/                       # Claude help center docs
│   └── visa/                         # Visa support docs
├── support_issues/                   # Input ticket CSVs
│   ├── sample_support_tickets.csv    # 10-ticket validation set
│   └── support_tickets.csv           # Full 29-ticket test set
├── artifacts/                        # HackerRank submission files
│   ├── code.zip                      # Clean code archive
│   └── output.csv                    # Final predictions
├── code/
│   ├── main.py                       # CLI entry point and argument parsing
│   └── support_triage/
│       ├── pipeline.py               # End-to-end orchestration
│       ├── retriever.py              # BM25 retrieval engine
│       ├── corpus.py                 # Load and chunk support documents
│       ├── classifier.py             # Domain/request/product classification
│       ├── escalation.py             # Safety and escalation decision rules
│       ├── responder.py              # Grounded response generation
│       ├── schema.py                 # Data types (Ticket, RetrievalHit, Classification, etc.)
│       ├── text.py                   # Tokenization, HTML stripping, text normalization
│       └── logging_utils.py          # Transcript logging
├── run.ps1                           # PowerShell runner
├── run.bat                           # Command Prompt runner
├── output.csv                        # Latest predictions
├── run_log.txt                       # Latest transcript
├── PROGRESS.md                       # Development timeline and notes
└── PRD.md                            # Product requirements document
```

## Key Design Decisions

### Two-Pass Retrieval

The pipeline runs retrieval twice per ticket:
- **First pass**: broad top 4 for initial classification
- **Second pass**: top 12 with domain bias for refined classification
- **Final hits**: domain-locked to classified domain, top 4

This prevents early domain commitment from biasing the final evidence.

### Domain Locking After Classification

Chunks are retrieved across all domains, but the final 4 chunks are filtered to match the classified domain (or kept as unknown). This ensures responses are grounded in the correct domain documentation.

### Escalation Triggers

Escalation is triggered by:
- Sensitive keywords in ticket text (fraud, credentials, legal, compliance, unauthorized access)
- Unknown domain classification
- Low retrieval score (insufficient evidence)
- Mixed domain evidence (top chunks span multiple domains)
- Account-specific access requests
- Destructive code requests or prompt injection attempts

### No Response Hallucination

Responses are generated from only the retrieved chunk text. Evidence sentences are extracted, cleaned of noise (URLs, markdown, code fragments, boilerplate), and assembled into a reply. The agent never speaks from outside the corpus.

### Classification Confidence

A confidence score (0.05–0.99) is computed from:
- Retrieval score signal (0.0–0.45)
- Rule-based keyword signal (0.0–0.45)
- Base 0.10

This feeds escalation decisions without being the sole trigger.

## Results

### Official Sample Validation (10 tickets)

| Field | Accuracy |
|-------|----------|
| status | 10/10 |
| request_type | 10/10 |
| product_area | 10/10 |

### Full Run (29 tickets)

- **23 replied, 6 escalated**
- Consistent with sample validation trends

## Submission Checklist

Upload to HackerRank:

1. `artifacts/code.zip` — source code only, no corpus
2. `artifacts/output.csv` — predictions for all tickets
3. `run_log.txt` — transcript log

## Future Roadmap

The pipeline is designed for incremental improvement along a clear path:

```mermaid
flowchart LR
    S1["Stage 1<br/>BM25 + Rules"] --> S2["Stage 2<br/>Hybrid Retrieval<br/>BM25 + Embeddings"]
    S2 --> S3["Stage 3<br/>LLM Rewrite<br/>Grounded Summarization"]
    S3 --> S4["Stage 4<br/>LLM Classification Fallback<br/>For Ambiguous Cases"]
    S4 --> S5["Stage 5<br/>Confidence Orchestration<br/>Rules + Retrieval + LLM"]

    style S1 fill:#4a5568,color:#fff
    style S2 fill:#2d3748,color:#fff
    style S3 fill:#1a202c,color:#fff
    style S4 fill:#2d3748,color:#fff
    style S5 fill:#4a5568,color:#fff
```

| Stage | Change | Why |
|-------|--------|-----|
| Current | BM25 + deterministic rules | Stable, explainable, fast |
| Stage 2 | BM25 + embedding rerank | Better semantic recall and paraphrase matching |
| Stage 3 | LLM rewrite from retrieved chunks | Cleaner responses without hallucination risk |
| Stage 4 | LLM classification fallback | Handle ambiguous edge cases |
| Stage 5 | Confidence-based orchestration | Route to best strategy per ticket |

Each stage maintains the grounding constraint — the system never invents policies or makes promises beyond the corpus.

## Judge Interview Notes

**Q: What makes this system safe?**
A: Every response is grounded in retrieved corpus text. We use hard escalation rules for sensitive keywords (fraud, credentials, legal). The system cannot hallucinate a policy because it only speaks from chunks it retrieved.

**Q: How does classification work?**
A: Keyword set intersection against hand-crafted maps per domain. Retrieval hits also boost domain scores. The top-scoring domain becomes the classified domain.

**Q: Why not use an LLM?**
A: LLMs introduce non-determinism, hallucination risk, API cost, and latency. For a safety-critical support triage system that must be explainable and auditable, deterministic rules with BM25 retrieval provide the right guarantees.

**Q: What happens with ambiguous tickets?**
A: Escalation. The escalation module checks for ambiguous retrieval evidence (mixed domains, low scores, sensitive keywords) and routes to a human specialist rather than guessing.

**Q: Can this scale to new domains?**
A: Yes — add a new domain section to `classifier.py` keyword maps, add corpus files, and the system handles it. No model retraining needed.