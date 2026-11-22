"""Analyze genuine Day 9 reviewer annotations with the standard library only."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agenticapi.evaluation.human_validation import (
    NoHumanDataError,
    analyze_annotations,
    write_csv,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute Day 9 inter-reviewer agreement")
    parser.add_argument("--reviewer1", type=Path, required=True)
    parser.add_argument("--reviewer2", type=Path, required=True)
    parser.add_argument("--adjudication", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/day9-human-validation"))
    args = parser.parse_args()

    try:
        result = analyze_annotations(args.reviewer1, args.reviewer2, args.adjudication)
    except NoHumanDataError as exc:
        print(f"NO_HUMAN_DATA: {exc}")
        print("No agreement outputs were generated.")
        return 0

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "annotation_analysis.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    rows = []
    for field, stats in result["analysis"]["fields"].items():
        rows.append(
            {
                "field": field,
                "n": stats["n"],
                "raw_agreement": stats["raw_agreement"],
                "cohen_kappa": stats["kappa"],
                "missing_pairs": stats["missing_pairs"],
                "unclear_or_not_applicable_pairs": stats["unclear_or_not_applicable_pairs"],
            }
        )
    write_csv(
        args.output_dir / "agreement_summary.csv",
        [
            "field",
            "n",
            "raw_agreement",
            "cohen_kappa",
            "missing_pairs",
            "unclear_or_not_applicable_pairs",
        ],
        rows,
    )
    print(f"WROTE {args.output_dir / 'annotation_analysis.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
