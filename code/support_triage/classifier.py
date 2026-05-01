from __future__ import annotations

from collections import Counter

from .schema import Classification, RetrievalHit
from .text import tokenize


DOMAIN_KEYWORDS = {
    "hackerrank": {
        "hackerrank",
        "assessment",
        "candidate",
        "test",
        "interview",
        "proctor",
        "recruiter",
        "score",
        "coding",
        "question",
        "invite",
    },
    "claude": {
        "claude",
        "anthropic",
        "model",
        "api",
        "console",
        "workspace",
        "subscription",
        "prompt",
        "project",
        "artifact",
        "usage",
    },
    "visa": {
        "visa",
        "card",
        "merchant",
        "issuer",
        "bank",
        "transaction",
        "payment",
        "fraud",
        "atm",
        "charge",
        "debit",
        "credit",
    },
}

REQUEST_KEYWORDS = {
    "feature_request": {
        "feature",
        "request",
        "add",
        "build",
        "integrate",
        "enhancement",
        "wish",
    },
    "invalid": {
        "actor",
        "weather",
        "recipe",
        "joke",
        "movie",
        "thank",
        "thanks",
        "homework",
        "unrelated",
        "ignore",
        "bitcoin",
        "crypto",
    },
    "fraud_security": {
        "fraud",
        "unauthorized",
        "stolen",
        "lost",
        "compromised",
        "hacked",
        "phishing",
        "scam",
        "suspicious",
        "security",
    },
    "billing": {
        "bill",
        "billing",
        "charged",
        "charge",
        "invoice",
        "refund",
        "subscription",
        "payment",
        "pricing",
        "receipt",
    },
    "account_access": {
        "login",
        "password",
        "account",
        "locked",
        "reset",
        "sign",
        "signin",
        "verify",
        "verification",
        "email",
    },
    "bug_technical": {
        "bug",
        "blocker",
        "down",
        "error",
        "crash",
        "broken",
        "fail",
        "failed",
        "issue",
        "loading",
        "inaccessible",
        "pages",
        "working",
        "timeout",
        "api",
        "integration",
    },
    "assessment_test": {
        "assessment",
        "test",
        "candidate",
        "score",
        "question",
        "invite",
        "proctor",
        "plagiarism",
        "interview",
    },
    "permissions_admin": {
        "permission",
        "admin",
        "owner",
        "role",
        "workspace",
        "team",
        "access",
        "organization",
        "user",
    },
    "policy_legal": {
        "legal",
        "privacy",
        "data",
        "delete",
        "gdpr",
        "terms",
        "policy",
        "compliance",
    },
    "how_to": {
        "how",
        "where",
        "setup",
        "configure",
        "change",
        "create",
        "enable",
        "disable",
        "use",
    },
}


def classify(ticket_text: str, retrieved: list[RetrievalHit]) -> Classification:
    tokens = set(tokenize(ticket_text))
    domain_scores = Counter()
    signals: list[str] = []

    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = len(tokens & keywords)
        if score:
            domain_scores[domain] += score
            signals.append(f"{domain}:{score} keyword hits")

    for domain in DOMAIN_KEYWORDS:
        if domain in tokens:
            domain_scores[domain] += 20
            signals.append(f"{domain}:explicit company/domain hint")

    for hit in retrieved[:3]:
        if hit.chunk.domain != "unknown":
            domain_scores[hit.chunk.domain] += max(1, int(hit.score * 4))

    if domain_scores:
        domain, domain_score = domain_scores.most_common(1)[0]
    else:
        domain, domain_score = "unknown", 0

    request_type, request_score = _best_label(tokens, REQUEST_KEYWORDS, "general_support")
    product_area = _product_area(domain, tokens, request_type)
    confidence = _confidence(domain_score, request_score, retrieved)
    return Classification(
        domain=domain,
        request_type=request_type,
        product_area=product_area,
        confidence=confidence,
        signals=signals,
    )


def _best_label(
    tokens: set[str],
    keyword_map: dict[str, set[str]],
    default: str,
) -> tuple[str, int]:
    scores = {
        label: len(tokens & keywords) for label, keywords in keyword_map.items()
    }
    best_label, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score == 0:
        return default, 0
    return best_label, best_score


def _product_area(domain: str, tokens: set[str], request_type: str) -> str:
    if request_type == "invalid":
        if tokens & {"actor", "movie", "conversation", "chat"}:
            return "conversation_management"
        return ""
    if request_type == "bug_technical" and tokens & {"down", "inaccessible"}:
        if tokens & {"resume", "builder"}:
            return "community"
        if tokens & {"site", "pages", "service"}:
            return ""

    if domain == "hackerrank":
        if tokens & {"resume", "builder", "apply"}:
            return "community"
        if tokens & {"billing", "payment", "refund", "subscription", "invoice", "pause"}:
            return "billing"
        if tokens & {"community", "delete", "password", "signup", "login"}:
            return "community"
        if tokens & {"remove", "employee", "interviewer", "user"}:
            return "user_management"
        if tokens & {"assessment", "test", "score", "candidate", "invite"}:
            return "screen"
        if tokens & {"interview", "codepair"}:
            return "interviews"
        if tokens & {"admin", "team", "recruiter", "permission"}:
            return "admin_and_team_management"
        return "hackerrank_general"

    if domain == "claude":
        if tokens & {"student", "students", "professor", "college", "university", "lti", "canvas"}:
            return "education"
        if tokens & {"private", "privacy", "delete", "temporary", "conversation"}:
            return "privacy"
        if tokens & {"bedrock", "aws"}:
            return "amazon_bedrock"
        if tokens & {"crawl", "crawling", "website"}:
            return "privacy"
        if tokens & {"api", "key", "console", "usage", "rate", "token"}:
            return "api_and_console"
        if tokens & {"subscription", "billing", "invoice", "refund", "plan"}:
            return "billing_and_plans"
        if tokens & {"workspace", "team", "organization", "admin"}:
            return "workspace_management"
        return "claude_general"

    if domain == "visa":
        if tokens & {"traveller's", "travellers", "traveler", "travelers", "cheques", "checks"}:
            return "travel_support"
        if tokens & {"lost", "stolen", "report"}:
            return "general_support"
        if tokens & {"fraud", "unauthorized", "compromised"}:
            return "fraud_and_card_security"
        if tokens & {"transaction", "merchant", "charge", "dispute", "refund"}:
            return "transactions_and_disputes"
        if tokens & {"atm", "travel", "international"}:
            return "card_usage"
        return "visa_general"

    return request_type


def _confidence(
    domain_score: int,
    request_score: int,
    retrieved: list[RetrievalHit],
) -> float:
    retrieval_signal = min(0.45, (retrieved[0].score if retrieved else 0.0) * 2.0)
    rule_signal = min(0.45, (domain_score + request_score) / 12.0)
    confidence = 0.10 + retrieval_signal + rule_signal
    return max(0.05, min(0.99, confidence))
