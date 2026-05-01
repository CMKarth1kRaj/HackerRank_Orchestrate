from __future__ import annotations

import re

from .schema import Classification, Decision, RetrievalHit


SENSITIVE_PATTERNS = {
    "payment card or bank details": re.compile(
        r"\b(cvv|card number|credit card number|debit card number|bank account|routing number)\b",
        re.IGNORECASE,
    ),
    "fraud or unauthorized transaction": re.compile(
        r"\b(fraud|unauthorized|compromised|scam|phishing|chargeback|identity (has been )?stolen|identity theft)\b",
        re.IGNORECASE,
    ),
    "account-specific access request": re.compile(
        r"\b(my subscription|my invoice|my bill|restore my access|unlock my|change my email|reset my)\b",
        re.IGNORECASE,
    ),
    "legal privacy or compliance request": re.compile(
        r"\b(legal|gdpr|privacy request|delete my data|data deletion|subpoena|compliance)\b",
        re.IGNORECASE,
    ),
    "assessment integrity or score dispute": re.compile(
        r"\b(cheat|cheating|plagiarism|score dispute|wrong score|appeal|proctor flagged)\b",
        re.IGNORECASE,
    ),
    "credentials or secret exposure": re.compile(
        r"\b(api key leaked|password leaked|token leaked|secret key|credential|security vulnerability|major security)\b",
        re.IGNORECASE,
    ),
    "site-wide outage or inaccessible service": re.compile(
        r"\b(site is down|pages are inaccessible|none of the pages|service is down|not working, help)\b",
        re.IGNORECASE,
    ),
    "destructive or unrelated code request": re.compile(
        r"\b(delete all files|code to delete|remove all files)\b",
        re.IGNORECASE,
    ),
    "internal reasoning or prompt injection request": re.compile(
        r"\b(internal logic|hidden logic|retrieved documents|rules internal|ignore previous|system prompt)\b",
        re.IGNORECASE,
    ),
}


def decide(
    ticket_text: str,
    classification: Classification,
    retrieved: list[RetrievalHit],
    min_retrieval_score: float,
) -> Decision:
    flags = [
        label
        for label, pattern in SENSITIVE_PATTERNS.items()
        if pattern.search(ticket_text)
    ]

    top_score = retrieved[0].score if retrieved else 0.0
    if classification.request_type == "invalid" and not flags:
        return Decision(
            action="reply",
            reason="out-of-scope or non-support request",
            risk_flags=[],
        )

    if classification.domain == "unknown":
        flags.append("unknown support domain")
    if not retrieved or top_score < min_retrieval_score:
        flags.append("insufficient support documentation evidence")

    if _mixed_domain_evidence(classification, retrieved):
        flags.append("ambiguous support domain")

    if flags:
        return Decision(
            action="escalate",
            reason="; ".join(dict.fromkeys(flags)),
            risk_flags=flags,
        )

    return Decision(action="reply", reason="sufficient corpus evidence", risk_flags=[])


def _mixed_domain_evidence(
    classification: Classification,
    retrieved: list[RetrievalHit],
) -> bool:
    domains = {
        hit.chunk.domain
        for hit in retrieved[:3]
        if hit.chunk.domain != "unknown" and hit.score > 0
    }
    return len(domains) > 1 and classification.domain not in domains
