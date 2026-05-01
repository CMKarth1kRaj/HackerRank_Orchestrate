# Support Triage Agent Progress

## Current Status

The project is submission-ready as a terminal-based support triage agent for the HackerRank Orchestrate challenge.

Upload-ready files are available here:

- `artifacts/code.zip`
- `artifacts/output.csv`

The code has also been pushed to GitHub:

- `https://github.com/CMKarth1kRaj/HackerRank_Orchestrate.git`
- Latest commit: `bfbb7fe Build support triage agent`

The root project is now self-contained for local runs. It no longer depends on `official_repo` during normal execution.

Run command:

```powershell
.\run.ps1
```

Command Prompt alternative:

```bat
run.bat
```

Latest full run:

- Input: `support_issues/support_tickets.csv`
- Corpus: `data/`
- Output: `output.csv`
- Result: 29 tickets processed, 23 replied, 6 escalated

Official sample validation:

- `status`: 10/10
- `request_type`: 10/10
- `product_area`: 10/10

## Timeline

### 2026-05-01 - Initial Planning

- Converted the challenge description into a one-page PRD.
- Identified the core requirements:
  - terminal-based agent
  - use only the provided support corpus
  - classify request type and product area
  - decide reply vs escalation
  - retrieve relevant support documentation
  - generate safe grounded responses
  - output a populated CSV
- Created `PRD.md`.

### 2026-05-01 - First MVP Implementation

- Built a Python standard-library implementation under `code/`.
- Added:
  - `code/main.py`
  - `code/support_triage/corpus.py`
  - `code/support_triage/retriever.py`
  - `code/support_triage/classifier.py`
  - `code/support_triage/escalation.py`
  - `code/support_triage/responder.py`
  - `code/support_triage/pipeline.py`
  - `code/support_triage/schema.py`
  - `code/support_triage/text.py`
  - `code/support_triage/logging_utils.py`
- Implemented the first pipeline:
  1. load corpus
  2. chunk documents
  3. load tickets
  4. retrieve relevant chunks
  5. classify domain/request/product area
  6. apply escalation rules
  7. generate response
  8. write CSV and log
- Verified syntax with bundled Python.
- Smoke-tested with temporary sample data.

### 2026-05-01 - Missing Data Debug

- Tried to run:

```powershell
python code/main.py --tickets support_issues/support_issues.csv --corpus data --output output.csv --log log.txt --show
```

- Hit `FileNotFoundError: Corpus directory not found: data`.
- Root cause: the official challenge repo/corpus had not been cloned yet.
- Added friendlier preflight checks to `code/main.py` so missing inputs print clear instructions instead of a traceback.

### 2026-05-01 - Official Repo Alignment

- Cloned the official HackerRank starter repo:

```text
https://github.com/interviewstreet/hackerrank-orchestrate-may26.git
```

- Clone initially hit a Windows long-path checkout issue.
- Fixed by enabling Git long paths for the cloned repo and restoring checkout.
- Confirmed official repo layout:
  - `data/`
  - `support_tickets/sample_support_tickets.csv`
  - `support_tickets/support_tickets.csv`
  - `support_tickets/output.csv`
  - `problem_statement.md`
  - `evalutation_criteria.md`
- Read the official README, problem statement, and evaluation criteria.

### 2026-05-01 - Output Schema Correction

- Updated the writer to match the official output schema:
  - `issue`
  - `subject`
  - `company`
  - `response`
  - `product_area`
  - `status`
  - `request_type`
  - `justification`
- Enforced official values:
  - `status`: `replied`, `escalated`
  - `request_type`: `product_issue`, `feature_request`, `bug`, `invalid`
- Updated `code/README.md`.

### 2026-05-01 - Sample Set Tuning

- Ran the agent against the 10 official sample tickets.
- Initial sample result showed weaknesses:
  - product area naming did not match expected official labels
  - Visa lost/stolen-card FAQs were over-escalated
  - invalid/out-of-scope cases were mapped too late
- Tuned product-area mapping for:
  - `screen`
  - `community`
  - `privacy`
  - `travel_support`
  - `general_support`
  - `conversation_management`
- Tuned request-type mapping for:
  - `product_issue`
  - `feature_request`
  - `bug`
  - `invalid`
- Tuned escalation for:
  - site-wide outages
  - score disputes
  - account-specific access
  - answerable Visa lost-card FAQ cases
- Re-ran official sample validation.
- Achieved:
  - `status`: 10/10
  - `request_type`: 10/10
  - `product_area`: 10/10

### 2026-05-01 - First Full Output Generation

- Copied finalized code into `official_repo/code/`.
- Generated predictions for all 29 official tickets.
- Initial final run:
  - 29 tickets processed
  - 25 replied
  - 4 escalated
- Wrote:
  - `official_repo/support_tickets/output.csv`
  - `official_repo/run_log.txt`

### 2026-05-01 - Manual Output Review

- Reviewed generated `output.csv`.
- Main risks found:
  - responses were too retrieval-dump-heavy
  - some answers included noisy markdown/HTML/document fragments
  - retrieval sometimes crossed domains
  - some sensitive tickets were not strict enough
  - prompt-injection-style requests needed safer handling
- Decided not to build a UI because the challenge explicitly requires a terminal-based agent.

### 2026-05-01 - Response and Safety Improvements

- Added domain-locked retrieval so final response evidence prefers the classified domain.
- Shortened user-facing responses.
- Removed raw citation text from responses.
- Added cleanup for:
  - URLs
  - markdown debris
  - HTML attributes
  - code/test-file fragments
  - noisy article boilerplate
- Strengthened escalation rules for:
  - identity theft
  - major security vulnerabilities
  - destructive code requests
  - prompt injection/internal logic requests
- Regenerated full predictions.
- Updated full run result:
  - 29 tickets processed
  - 23 replied
  - 6 escalated

### 2026-05-01 - Simple Run Commands

- Added root-level runner scripts:
  - `run.ps1`
  - `run.bat`
- PowerShell command:

```powershell
.\run.ps1
```

- Command Prompt command:

```bat
run.bat
```

- These regenerate root `output.csv`.

### 2026-05-01 - Root Project Made Self-Contained

- Copied official corpus into root:
  - `data/`
- Copied official ticket inputs into root:
  - `support_issues/sample_support_tickets.csv`
  - `support_issues/support_tickets.csv`
- Updated `run.ps1` and `run.bat` to use root paths:
  - `code/main.py`
  - `data/`
  - `support_issues/support_tickets.csv`
  - `output.csv`
  - `run_log.txt`
- Confirmed the project no longer needs `official_repo` for normal execution.

### 2026-05-01 - Submission Artifacts

- Created upload-ready artifacts:
  - `artifacts/code.zip`
  - `artifacts/output.csv`
- Removed Python cache files before rebuilding `code.zip`.
- Confirmed `code.zip` excludes:
  - corpus data
  - ticket CSVs
  - generated outputs
  - Python caches
  - virtual environments
  - build artifacts

### 2026-05-01 - GitHub Push

- Added `.gitignore`.
- Ignored:
  - `data/`
  - `support_issues/`
  - `support_tickets/`
  - `official_repo/`
  - `artifacts/`
  - generated CSV/log files
  - Python caches
  - virtual environments
  - editor files
- Committed source/docs/runners.
- Pushed to:

```text
https://github.com/CMKarth1kRaj/HackerRank_Orchestrate.git
```

- Commit:

```text
bfbb7fe Build support triage agent
```

## Submission Checklist

Upload these on HackerRank:

1. Code zip:

```text
artifacts/code.zip
```

2. Predictions CSV:

```text
artifacts/output.csv
```

3. Chat transcript:

```text
log.txt
```

If the official transcript file is not available, use a manually prepared transcript/summary from the development conversation.

## Judge Interview Notes

Main design explanation:

- This is a deterministic terminal-based RAG-style pipeline.
- It uses only the provided local corpus.
- It separates corpus loading, retrieval, classification, escalation, response generation, and CSV writing.
- It escalates sensitive, high-risk, account-specific, unsupported, or ambiguous cases.
- It was tuned against official sample tickets and validated on the expected sample labels.

Known limitations:

- Retrieval is BM25-style keyword retrieval, not semantic vector retrieval.
- Responses are deterministic and concise, but less flexible than a strong LLM-based answer generator.
- Some product-area decisions may still be imperfect on hidden-style cases.
- The strongest current quality risk is response nuance and retrieval relevance, not schema correctness.
