from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    text: str
    raw: dict[str, Any]


@dataclass(frozen=True)
class DocumentChunk:
    doc_id: str
    source_path: str
    title: str
    domain: str
    text: str


@dataclass(frozen=True)
class RetrievalHit:
    chunk: DocumentChunk
    score: float


@dataclass
class Classification:
    domain: str
    request_type: str
    product_area: str
    confidence: float
    signals: list[str] = field(default_factory=list)


@dataclass
class Decision:
    action: str
    reason: str
    risk_flags: list[str] = field(default_factory=list)


@dataclass
class TriageResult:
    ticket: Ticket
    classification: Classification
    decision: Decision
    retrieved: list[RetrievalHit]
    response: str

    def to_output_row(self) -> dict[str, Any]:
        row = {
            "issue": _get_raw(self.ticket.raw, "issue"),
            "subject": _get_raw(self.ticket.raw, "subject"),
            "company": _get_raw(self.ticket.raw, "company"),
            "response": self.response,
            "product_area": self.classification.product_area,
            "status": "replied"
            if self.decision.action == "reply"
            else "escalated",
            "request_type": _official_request_type(
                self.classification.request_type,
                self.decision.action,
            ),
            "justification": _justification(self),
        }
        return row


def _get_raw(row: dict[str, Any], column: str) -> str:
    for key, value in row.items():
        if key.lower() == column.lower():
            return "" if value is None else str(value)
    return ""


def _official_request_type(internal_type: str, action: str) -> str:
    if internal_type == "feature_request":
        return "feature_request"
    if internal_type == "bug_technical":
        return "bug"
    if internal_type == "invalid":
        return "invalid"
    if internal_type == "general_support" and action == "escalate":
        return "invalid"
    return "product_issue"


def _justification(result: TriageResult) -> str:
    docs = "; ".join(hit.chunk.doc_id for hit in result.retrieved[:3])
    if result.decision.action == "escalate":
        base = f"Escalated because {result.decision.reason}."
    else:
        base = "Replied because the retrieved corpus evidence was sufficient."
    if docs:
        return f"{base} Relevant docs: {docs}."
    return base
