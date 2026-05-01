# Support Triage Agent

This is a terminal-based MVP for the HackerRank multi-domain support triage challenge.

## Run

From the project root, the easiest command is:

```powershell
.\run.ps1
```

Or from Command Prompt:

```bat
run.bat
```

Those wrappers run the root project paths and regenerate `output.csv`.

Manual equivalent:

```bash
python code/main.py --tickets support_issues/support_issues.csv --corpus data --output output.csv --log log.txt --show
```

The implementation uses only local files in the provided corpus. It does not call web pages or external APIs.

## Pipeline

1. Load and chunk the support corpus.
2. Classify ticket domain, request type, and product area.
3. Retrieve top matching support documentation chunks.
4. Apply escalation rules for sensitive, risky, ambiguous, or unsupported cases.
5. Generate a grounded response using retrieved documentation.
6. Write the predictions CSV and transcript log.

## Output Columns

The writer produces the official submission columns:

- `issue`
- `subject`
- `company`
- `response`
- `product_area`
- `status`
- `request_type`
- `justification`

Internal logs also track:

- `domain`
- `confidence`
- `retrieved_doc_ids`

Allowed output values are enforced for `status` (`replied` or `escalated`) and `request_type` (`product_issue`, `feature_request`, `bug`, or `invalid`).
