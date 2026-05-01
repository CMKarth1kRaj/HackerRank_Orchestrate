from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from .classifier import classify
from .corpus import load_corpus
from .escalation import decide
from .logging_utils import TranscriptLogger
from .responder import generate_response
from .retriever import Retriever
from .schema import Ticket, TriageResult
from .text import normalize_space


ID_COLUMNS = ("ticket_id", "id", "issue_id", "case_id", "support_id")
TEXT_COLUMNS = (
    "ticket",
    "ticket_text",
    "text",
    "issue",
    "description",
    "message",
    "body",
    "query",
    "question",
)
SUBJECT_COLUMNS = ("subject", "title", "summary")


class TriagePipeline:
    def __init__(
        self,
        corpus_dir: Path,
        top_k: int = 4,
        min_retrieval_score: float = 0.035,
    ) -> None:
        self.corpus_dir = corpus_dir
        self.top_k = top_k
        self.min_retrieval_score = min_retrieval_score
        self.chunks = load_corpus(corpus_dir)
        self.retriever = Retriever(self.chunks)

    def run_csv(
        self,
        tickets_path: Path,
        output_path: Path,
        log_path: Path,
        show: bool = False,
    ) -> dict[str, Any]:
        tickets = load_tickets(tickets_path)
        logger = TranscriptLogger(log_path)
        results: list[TriageResult] = []

        for ticket in tickets:
            result = self.run_ticket(ticket)
            results.append(result)
            logger.log_result(result)
            if show:
                print(
                    f"{ticket.ticket_id}: {result.decision.action} | "
                    f"{result.classification.domain} | "
                    f"{result.classification.request_type}"
                )

        write_results(output_path, results)
        reply_count = sum(1 for item in results if item.decision.action == "reply")
        return {
            "total": len(results),
            "reply": reply_count,
            "escalate": len(results) - reply_count,
            "output": str(output_path),
            "log": str(log_path),
        }

    def run_ticket(self, ticket: Ticket) -> TriageResult:
        initial_hits = self.retriever.search(ticket.text, top_k=self.top_k)
        initial_classification = classify(ticket.text, initial_hits)
        hits = self.retriever.search(
            ticket.text,
            top_k=max(self.top_k * 3, self.top_k),
            preferred_domain=initial_classification.domain,
        )
        classification = classify(ticket.text, hits)
        hits = _domain_locked_hits(hits, classification.domain, self.top_k)
        classification = classify(ticket.text, hits)
        decision = decide(
            ticket.text,
            classification,
            hits,
            min_retrieval_score=self.min_retrieval_score,
        )
        response = generate_response(ticket.text, classification, decision, hits)
        return TriageResult(
            ticket=ticket,
            classification=classification,
            decision=decision,
            retrieved=hits,
            response=response,
        )


def _domain_locked_hits(
    hits: list,
    domain: str,
    top_k: int,
) -> list:
    if domain == "unknown":
        return hits[:top_k]
    locked = [hit for hit in hits if hit.chunk.domain in {domain, "unknown"}]
    return (locked or hits)[:top_k]


def load_tickets(path: Path) -> list[Ticket]:
    if not path.exists():
        raise FileNotFoundError(f"Ticket CSV not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)

    tickets: list[Ticket] = []
    for idx, row in enumerate(rows, start=1):
        ticket_id = _first_present(row, ID_COLUMNS) or str(idx)
        text = _ticket_text(row)
        tickets.append(Ticket(ticket_id=ticket_id, text=text, raw=row))
    return tickets


def write_results(path: Path, results: list[TriageResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [result.to_output_row() for result in results]
    fieldnames: list[str] = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _ticket_text(row: dict[str, str]) -> str:
    parts: list[str] = []
    company = _case_insensitive_get(row, "company")
    if company and company.lower() != "none":
        parts.append(company)
    for column in SUBJECT_COLUMNS:
        value = _case_insensitive_get(row, column)
        if value:
            parts.append(value)
    for column in TEXT_COLUMNS:
        value = _case_insensitive_get(row, column)
        if value:
            parts.append(value)

    if not parts:
        parts = [value for value in row.values() if value]
    return normalize_space(" ".join(parts))


def _first_present(row: dict[str, str], columns: tuple[str, ...]) -> str:
    for column in columns:
        value = _case_insensitive_get(row, column)
        if value:
            return value
    return ""


def _case_insensitive_get(row: dict[str, str], column: str) -> str:
    for key, value in row.items():
        if key.lower() == column.lower() and value:
            return value.strip()
    return ""
