# Multi-Domain Support Triage Agent PRD

## Goal
Build a terminal-based support triage agent that safely handles support tickets across HackerRank Support, Claude Help Center, and Visa Support. The agent should classify each ticket, retrieve relevant documentation from the provided corpus only, decide whether to reply or escalate, and generate a grounded response.

## Inputs
- Support ticket CSV containing ticket text and optional identifiers.
- Provided support corpus for HackerRank, Claude, and Visa.
- CLI arguments for ticket path, corpus path, output CSV path, transcript log path, and retrieval settings.

## Outputs
- Populated predictions CSV for `support_issues/support_issues.csv`.
- `log.txt` transcript showing classification, retrieval, decision, and generated response for each ticket.
- Code zip containing only the implementation under `code/`.

## Constraints
- Terminal-based execution only.
- Use only the provided support corpus for support-policy content.
- Avoid hallucinated policies, unsupported instructions, or account-specific promises.
- Escalate high-risk, sensitive, account-specific, ambiguous, or unsupported cases.
- Keep the pipeline explainable for the AI judge interview.
