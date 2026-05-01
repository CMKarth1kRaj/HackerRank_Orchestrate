from __future__ import annotations

from pathlib import Path

from .schema import TriageResult


class TranscriptLogger:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")

    def log_result(self, result: TriageResult) -> None:
        lines = [
            "=" * 80,
            f"ticket_id: {result.ticket.ticket_id}",
            f"ticket_text: {result.ticket.text}",
            (
                "classification: "
                f"domain={result.classification.domain}, "
                f"request_type={result.classification.request_type}, "
                f"product_area={result.classification.product_area}, "
                f"confidence={result.classification.confidence:.2f}"
            ),
            f"decision: {result.decision.action}",
            f"decision_reason: {result.decision.reason}",
            "retrieved_docs:",
        ]
        for hit in result.retrieved:
            lines.append(
                f"- {hit.chunk.doc_id} | domain={hit.chunk.domain} | "
                f"score={hit.score:.4f} | title={hit.chunk.title}"
            )
        lines.extend(["response:", result.response, ""])
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
            handle.write("\n")
