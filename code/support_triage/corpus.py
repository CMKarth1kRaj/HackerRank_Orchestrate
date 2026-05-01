from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from .schema import DocumentChunk
from .text import normalize_space, strip_html


SUPPORTED_EXTENSIONS = {".txt", ".md", ".html", ".htm", ".csv", ".json"}


def load_corpus(root: Path) -> list[DocumentChunk]:
    if not root.exists():
        raise FileNotFoundError(f"Corpus directory not found: {root}")

    chunks: list[DocumentChunk] = []
    for path in sorted(_iter_supported_files(root)):
        text = _read_supported_file(path)
        if not text:
            continue
        title = _title_for(path, text)
        domain = infer_domain(str(path), text)
        for idx, chunk_text in enumerate(_chunk_text(text)):
            doc_id = f"{path.relative_to(root).as_posix()}#chunk-{idx + 1}"
            chunks.append(
                DocumentChunk(
                    doc_id=doc_id,
                    source_path=str(path),
                    title=title,
                    domain=domain,
                    text=chunk_text,
                )
            )
    if not chunks:
        raise ValueError(f"No supported corpus files found under {root}")
    return chunks


def infer_domain(path_value: str, text: str) -> str:
    haystack = f"{path_value} {text[:1000]}".lower()
    scores = {
        "hackerrank": sum(
            1
            for term in (
                "hackerrank",
                "candidate",
                "assessment",
                "coding test",
                "interview",
                "recruiter",
            )
            if term in haystack
        ),
        "claude": sum(
            1
            for term in (
                "claude",
                "anthropic",
                "model",
                "workspace",
                "console",
                "api key",
            )
            if term in haystack
        ),
        "visa": sum(
            1
            for term in (
                "visa",
                "card",
                "issuer",
                "merchant",
                "transaction",
                "payment",
            )
            if term in haystack
        ),
    }
    best_domain, best_score = max(scores.items(), key=lambda item: item[1])
    return best_domain if best_score > 0 else "unknown"


def _iter_supported_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield path


def _read_supported_file(path: Path) -> str:
    try:
        raw = path.read_text(encoding="utf-8-sig", errors="ignore")
    except OSError:
        return ""

    suffix = path.suffix.lower()
    if suffix in {".html", ".htm"}:
        return strip_html(raw)
    if suffix == ".json":
        return _json_to_text(raw)
    if suffix == ".csv":
        return _csv_to_text(raw)
    return normalize_space(raw)


def _json_to_text(raw: str) -> str:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return normalize_space(raw)
    return normalize_space(" ".join(_flatten_json(value)))


def _flatten_json(value: object) -> Iterable[str]:
    if isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _flatten_json(item)
    elif isinstance(value, list):
        for item in value:
            yield from _flatten_json(item)
    elif value is not None:
        yield str(value)


def _csv_to_text(raw: str) -> str:
    rows: list[str] = []
    reader = csv.reader(raw.splitlines())
    for row in reader:
        rows.append(" ".join(cell for cell in row if cell))
    return normalize_space(" ".join(rows))


def _title_for(path: Path, text: str) -> str:
    for line in text.splitlines():
        clean = normalize_space(line.strip("# "))
        if clean:
            return clean[:120]
    return path.stem.replace("_", " ").replace("-", " ").title()


def _chunk_text(text: str, chunk_size: int = 1200, overlap: int = 180) -> Iterable[str]:
    text = normalize_space(text)
    if len(text) <= chunk_size:
        yield text
        return

    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            split_at = text.rfind(". ", start, end)
            if split_at > start + chunk_size // 2:
                end = split_at + 1
        yield text[start:end].strip()
        if end >= len(text):
            break
        start = max(0, end - overlap)
