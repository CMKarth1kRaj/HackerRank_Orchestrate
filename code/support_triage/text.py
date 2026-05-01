from __future__ import annotations

import re
from html.parser import HTMLParser


STOPWORDS = {
    "a",
    "about",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "for",
    "from",
    "how",
    "i",
    "if",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "our",
    "please",
    "support",
    "that",
    "the",
    "this",
    "to",
    "with",
    "you",
    "your",
}


TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_'-]*", re.IGNORECASE)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            self.parts.append(text)

    def get_text(self) -> str:
        return " ".join(self.parts)


def strip_html(value: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(value)
    return normalize_space(parser.get_text())


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def tokenize(value: str) -> list[str]:
    return [
        token.lower()
        for token in TOKEN_RE.findall(value)
        if len(token) > 1 and token.lower() not in STOPWORDS
    ]


def split_sentences(value: str) -> list[str]:
    return [normalize_space(part) for part in SENTENCE_RE.split(value) if part.strip()]


def truncate(value: str, limit: int) -> str:
    value = normalize_space(value)
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."
