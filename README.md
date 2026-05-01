# HackerRank Orchestrate Support Triage Agent

Terminal-based support triage agent for the HackerRank Orchestrate multi-domain support challenge.

The agent handles tickets across HackerRank, Claude, and Visa using only the provided local support corpus.

## What It Does

For each support ticket, the agent:

1. Loads the local support corpus.
2. Retrieves relevant support documentation.
3. Classifies the ticket domain, request type, and product area.
4. Decides whether to reply or escalate.
5. Generates a safe, grounded response.
6. Writes the official predictions CSV.

## Quick Run

From the project root:

```powershell
.\run.ps1
```

Command Prompt alternative:

```bat
run.bat
```

Manual command:

```bash
python code/main.py --tickets support_issues/support_tickets.csv --corpus data --output output.csv --log run_log.txt --show
```

## Submission Files

Upload these to HackerRank:

- `artifacts/code.zip`
- `artifacts/output.csv`
- chat transcript `log.txt`

The public GitHub repo intentionally ignores the challenge corpus, generated outputs, and submission artifacts.

## Architecture

- `code/main.py` - CLI entry point
- `code/support_triage/corpus.py` - corpus loading and chunking
- `code/support_triage/retriever.py` - BM25-style retrieval
- `code/support_triage/classifier.py` - domain/request/product classification
- `code/support_triage/escalation.py` - safety and escalation rules
- `code/support_triage/responder.py` - grounded response generation
- `code/support_triage/pipeline.py` - end-to-end orchestration

## Notes

- No external dependencies are required.
- No live web access is used.
- The official sample set matched 10/10 for `status`, `request_type`, and `product_area` after tuning.
