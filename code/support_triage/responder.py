from __future__ import annotations

import re
from html import unescape

from .schema import Classification, Decision, RetrievalHit
from .text import split_sentences, tokenize, truncate


def generate_response(
    ticket_text: str,
    classification: Classification,
    decision: Decision,
    retrieved: list[RetrievalHit],
) -> str:
    evidence = _evidence_sentences(ticket_text, retrieved)
    citations = _citation_text(retrieved)

    if decision.action == "escalate":
        response = (
            "Thanks for reaching out. This needs review by a human support "
            "specialist because it may involve account-specific, sensitive, or "
            "unsupported handling. "
        )
        response += (
            "I cannot make changes, disclose internal logic, or promise a specific "
            "outcome here, but the support team can review the details and advise "
            "on the next step."
        )
        return truncate(response, 850)

    if classification.request_type == "invalid":
        response = (
            "Thanks for the message. This does not appear to be a support request "
            "covered by the provided support corpus, so I cannot provide a product "
            "support answer for it."
        )
        return truncate(response, 500)

    response = "Thanks for reaching out. "
    if evidence:
        response += " ".join(evidence[:2])
    else:
        response += (
            "I could not find enough direct support-document evidence to give a "
            "specific self-serve answer."
        )
    response += (
        " If this requires account-specific action or the documented steps do not "
        "resolve the issue, contact support for a manual review."
    )
    return truncate(response, 850)


def _evidence_sentences(ticket_text: str, retrieved: list[RetrievalHit]) -> list[str]:
    query_terms = set(tokenize(ticket_text))
    selected: list[tuple[int, str]] = []

    for hit in retrieved[:3]:
        for sentence in split_sentences(hit.chunk.text):
            if _is_noisy_sentence(sentence):
                continue
            sentence_terms = set(tokenize(sentence))
            overlap = len(query_terms & sentence_terms)
            if overlap:
                selected.append((overlap, sentence))

    selected.sort(key=lambda item: item[0], reverse=True)
    unique: list[str] = []
    seen: set[str] = set()
    for _, sentence in selected:
        clean = truncate(sentence, 260)
        key = clean.lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(_clean_sentence(clean))
        if len(unique) >= 3:
            break
    return unique


def _is_noisy_sentence(sentence: str) -> bool:
    clean = sentence.strip()
    if len(clean) < 35:
        return True
    if len(clean) > 320:
        return True
    if re.search(r"https?://|www\.|!\[|\]\(|#{2,}|^\s*[-*]\s*$", clean):
        return True
    if re.search(r"\b(src/|\.test\.js|\.js|\.py|class=|data-|key-pair-id|amp;)", clean, re.IGNORECASE):
        return True
    if clean.count("|") >= 2 or clean.count("{") or clean.count("}") or clean.count("`") >= 2:
        return True
    lower = clean.lower()
    noisy_phrases = (
        "table of contents",
        "was this article helpful",
        "related articles",
        "for more information, see",
        "click here",
    )
    return any(phrase in lower for phrase in noisy_phrases)


def _clean_sentence(sentence: str) -> str:
    clean = unescape(sentence)
    clean = re.sub(r"[*_`#>]+", "", clean)
    clean = re.sub(r"\[[^\]]+\]\([^)]+\)", "", clean)
    clean = re.sub(r"<[^>]+>", "", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return truncate(clean, 240)


def _citation_text(retrieved: list[RetrievalHit]) -> str:
    if not retrieved:
        return ""
    return "; ".join(
        f"{hit.chunk.doc_id} ({hit.score:.3f})" for hit in retrieved[:3]
    )
