from __future__ import annotations

import argparse
import sys
from pathlib import Path

from support_triage.pipeline import TriagePipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the multi-domain support triage agent."
    )
    parser.add_argument(
        "--tickets",
        default="support_issues/support_issues.csv",
        help="Input support tickets CSV.",
    )
    parser.add_argument(
        "--corpus",
        default="data",
        help="Directory containing the provided support corpus.",
    )
    parser.add_argument(
        "--output",
        default="output.csv",
        help="Output predictions CSV path.",
    )
    parser.add_argument(
        "--log",
        default="log.txt",
        help="Transcript log path.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=4,
        help="Number of support documentation chunks to retrieve.",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.035,
        help="Minimum retrieval score required for direct replies.",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Print a concise terminal summary while running.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    tickets_path = Path(args.tickets)
    corpus_dir = Path(args.corpus)
    output_path = Path(args.output)
    log_path = Path(args.log)

    missing: list[str] = []
    if not corpus_dir.exists():
        missing.append(f"corpus directory: {corpus_dir}")
    if not tickets_path.exists():
        missing.append(f"tickets CSV: {tickets_path}")
    if missing:
        print("Cannot run support triage because required input is missing.", file=sys.stderr)
        for item in missing:
            print(f"- Missing {item}", file=sys.stderr)
        print(
            "\nExpected layout:\n"
            "  data/                         # provided support corpus\n"
            "  support_issues/support_issues.csv\n\n"
            "Add or unzip the challenge data into this project root, or pass the real "
            "paths with --corpus and --tickets.",
            file=sys.stderr,
        )
        return 2

    pipeline = TriagePipeline(
        corpus_dir=corpus_dir,
        top_k=args.top_k,
        min_retrieval_score=args.min_score,
    )
    summary = pipeline.run_csv(
        tickets_path=tickets_path,
        output_path=output_path,
        log_path=log_path,
        show=args.show,
    )
    print(
        "Processed {total} tickets: {reply} reply, {escalate} escalate. "
        "Wrote {output} and {log}.".format(**summary)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
