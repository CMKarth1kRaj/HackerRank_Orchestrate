# Support Triage Agent Progress

## Current Status

We created a terminal-based MVP for the Multi-Domain Support Triage Challenge. The workspace did not include the official challenge repository, `data/` corpus, or `support_issues/` CSVs yet, so the implementation is designed to run as soon as those folders are added.

The implementation lives under `code/` and uses only the Python standard library. It does not call external APIs, scrape support sites, or use live web content. This keeps the solution aligned with the challenge requirement to use only the provided support corpus.

## What Was Built

- `PRD.md`: one-page product requirements document.
- `code/main.py`: terminal CLI entry point.
- `code/README.md`: quick usage notes for the code package.
- `code/requirements.txt`: documents that no external dependencies are required.
- `code/support_triage/corpus.py`: loads and chunks local corpus files.
- `code/support_triage/retriever.py`: BM25-style keyword retrieval over corpus chunks.
- `code/support_triage/classifier.py`: classifies domain, request type, and product area.
- `code/support_triage/escalation.py`: applies safety and escalation rules.
- `code/support_triage/responder.py`: generates grounded responses from retrieved evidence.
- `code/support_triage/pipeline.py`: orchestrates CSV input, triage, output CSV, and transcript logging.
- `code/support_triage/schema.py`: shared dataclasses for tickets, documents, retrieval hits, decisions, and results.
- `code/support_triage/text.py`: text normalization, tokenization, HTML stripping, and sentence splitting helpers.
- `code/support_triage/logging_utils.py`: writes `log.txt` transcript entries.

## Pipeline

The agent runs this flow for every ticket:

1. Load the support corpus from the local `data/` directory.
2. Chunk supported corpus files: `.txt`, `.md`, `.html`, `.htm`, `.csv`, and `.json`.
3. Load tickets from `support_issues/support_issues.csv`.
4. Retrieve the most relevant corpus chunks.
5. Classify the ticket into:
   - `domain`
   - `request_type`
   - `product_area`
6. Apply escalation rules for sensitive or unsupported cases.
7. Generate either:
   - a grounded support response, or
   - an escalation-safe response.
8. Write the populated output CSV.
9. Write a transcript log to `log.txt`.

## Output Columns

The pipeline now writes the official HackerRank submission columns:

- `issue`
- `subject`
- `company`
- `response`
- `product_area`
- `status`
- `request_type`
- `justification`

The official allowed values are:

- `status`: `replied`, `escalated`
- `request_type`: `product_issue`, `feature_request`, `bug`, `invalid`

Internal logs still track extra debugging fields:

- `domain`
- `confidence`
- `retrieved_doc_ids`

## How To Test

Once the official challenge files are present, the expected layout should look like this:

```text
.
+-- code/
+-- data/
+-- support_issues/
|   +-- support_issues.csv
+-- PRD.md
+-- PROGRESS.md
```

Run the agent:

```bash
python code/main.py --tickets support_issues/support_issues.csv --corpus data --output output.csv --log log.txt --show
```

If `python` is not available on PATH in this desktop environment, use the bundled runtime:

```powershell
& 'C:\Users\033517744\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' code\main.py --tickets support_issues/support_issues.csv --corpus data --output output.csv --log log.txt --show
```

Expected generated files:

- `output.csv`: populated predictions CSV.
- `log.txt`: transcript-style run log for the submission.

## Verification Already Done

- Compiled the Python code successfully with the bundled Python runtime.
- Ran a smoke test using temporary sample corpus and ticket data.
- Confirmed that a sample Visa stolen-card ticket was classified as Visa fraud/security and escalated with corpus-based evidence.

The real challenge tickets have not been run yet because the official `data/` and `support_issues/` folders are not currently in the workspace.

## Known Gaps / Next Steps

- Add the official corpus and ticket CSVs to the workspace.
- Run the full support issue set.
- Inspect `output.csv` for schema compatibility with HackerRank submission expectations.
- Tune escalation thresholds and keyword rules based on validation examples.
- If expected outputs are provided for some tickets, compare predictions and improve weak cases.
- Confirm the exact official input folder names after downloading/cloning the challenge starter repo.
- Add an evaluation script if expected outputs are available for sample tickets.
- Consider improving retrieval with richer document metadata, query expansion, and better confidence scoring.
- Zip only the `code/` directory for the code submission, excluding corpus and generated files.

## Progress Log

### 2026-05-01

- Converted the challenge description into a one-page PRD.
- Implemented the first terminal-based support triage MVP.
- Added corpus loading, retrieval, classification, escalation, grounded response generation, CSV writing, and transcript logging.
- Verified syntax with bundled Python.
- Smoke-tested the pipeline with temporary local data.
- Added this `PROGRESS.md` file as the shared progress tracker.
- Investigated a `FileNotFoundError: Corpus directory not found: data` run failure. Cause: the official `data/` corpus folder and `support_issues/` folder are not present in the project root yet.
- Updated `code/main.py` with friendly preflight checks so missing corpus/ticket inputs produce clear instructions instead of a Python traceback.
- Clarified that the missing data should come from the official HackerRank challenge starter repository and/or the provided `support_tickets.zip`, not from live websites.
- Decided that a UI is not needed because the challenge explicitly requires a terminal-based agent.
- Identified that the current MVP is a valid baseline but likely not enough to maximize winning chances without running official data, validating output schema, tuning rules/retrieval, and adding evaluation.
- Cloned the official repository from `https://github.com/interviewstreet/hackerrank-orchestrate-may26.git` into `official_repo/`.
- Fixed the Windows long-path checkout issue by enabling Git `core.longpaths` in the cloned repo and restoring the checkout.
- Read the official README, problem statement, and evaluation criteria. Confirmed the required output columns and allowed values.
- Updated the output writer to produce the official schema: `issue`, `subject`, `company`, `response`, `product_area`, `status`, `request_type`, `justification`.
- Ran the agent on the 10 official sample tickets. The first aligned run exposed weak product-area mapping and over-escalation for Visa lost/stolen-card style FAQs.
- Tuned product-area mapping for sample-observed categories including `screen`, `community`, `privacy`, `travel_support`, `general_support`, and `conversation_management`.
- Relaxed escalation for answerable lost/stolen Visa FAQ cases while keeping fraud/unauthorized/compromised patterns sensitive.
- Achieved 10/10 agreement with the official sample tickets for `status`, `request_type`, and `product_area`.
- Copied the finalized code into `official_repo/code/`, corrected an accidental nested package copy, and regenerated `official_repo/support_tickets/output.csv` for all 29 official tickets.
- Final generated prediction run: 29 tickets processed, 25 replied, 4 escalated.
- Cleaned generated Python `__pycache__` artifacts from the code directories so they are not included in the code zip.
- Added simple terminal runners: `run.ps1` for PowerShell and `run.bat` for Command Prompt. These regenerate `official_repo/support_tickets/output.csv` in one command.
- Reviewed user feedback on `output.csv`: response quality and retrieval grounding were the biggest risks, not CSV formatting.
- Added domain-locked retrieval so response evidence is filtered to the classified company/domain where possible.
- Shortened and cleaned response generation to avoid raw chunk dumps, URLs, markdown debris, HTML attributes, and internal citation text in user-facing responses.
- Strengthened safety handling for identity theft, major security vulnerabilities, destructive code requests, and internal-logic/prompt-injection requests.
- Regenerated final predictions after cleanup. Latest run: 29 tickets processed, 23 replied, 6 escalated.
- Made the root project self-contained so it no longer depends on `official_repo` for normal execution.
- Copied the official corpus into root `data/` and official ticket inputs into root `support_issues/`.
- Updated `run.ps1` and `run.bat` to run `code/main.py` against root `data/` and `support_issues/support_tickets.csv`, writing root `output.csv`.
- Created upload-ready artifacts in `artifacts/`: `code.zip` and `output.csv`.
- Rebuilt `artifacts/code.zip` after removing Python `__pycache__` files so the zip is clean.
- Added `.gitignore` to keep the public repo focused on source/docs and exclude corpus data, tickets, generated outputs, caches, and submission artifacts.
