from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

SUPPORTED_DECISIONS = {"apply", "hold", "skip"}
ALLOWED_NEXT_STEPS = {
    "apply": ["update_tracker", "promote_job"],
    "hold": ["keep_in_inbox", "revisit_later"],
    "skip": ["promote_job"],
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Record a human review decision.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--job-slug", required=True, help="Job slug under outputs/.")
    parser.add_argument("--decision", required=True, help="Decision: apply, hold, or skip.")
    parser.add_argument("--notes", default="", help="Optional human notes for the decision.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite decision.json if it already exists.",
    )
    return parser.parse_args(argv)


def build_decision_payload(job_slug: str, decision: str, notes: str, review_file: Path) -> dict:
    if decision not in SUPPORTED_DECISIONS:
        raise ValueError(f"Unsupported decision: {decision}")
    return {
        "job_slug": job_slug,
        "decision": decision,
        "notes": notes,
        "decided_at": datetime.now(UTC).isoformat(),
        "review_file": str(review_file),
        "allowed_next_steps": ALLOWED_NEXT_STEPS[decision],
    }


def write_decision(path: Path, payload: dict, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"decision.json already exists. Re-run with --force: {path}")
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def record_decision(
    workspace: Path, job_slug: str, decision: str, notes: str, force: bool
) -> tuple[list[str], bool]:
    output_dir = workspace / "outputs" / job_slug
    review_file = output_dir / "application_review.md"
    decision_file = output_dir / "decision.json"
    lines = [f"Output directory: {output_dir}"]

    try:
        if not review_file.is_file():
            raise FileNotFoundError(f"application_review.md not found: {review_file}")
        payload = build_decision_payload(job_slug, decision, notes, review_file)
        write_decision(decision_file, payload, force=force)
    except (FileNotFoundError, FileExistsError, OSError, ValueError) as exc:
        return [*lines, f"❌ {exc}"], False

    lines.append(f"✅ Recorded decision: {decision_file}")
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = record_decision(
        workspace=workspace,
        job_slug=args.job_slug,
        decision=args.decision,
        notes=args.notes,
        force=args.force,
    )
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
