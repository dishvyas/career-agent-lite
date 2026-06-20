from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

REQUIRED_COLUMNS = {"company", "title", "status", "source_url"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Append a tracker row into applications.csv.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--tracker-row", required=True, help="Path to tracker_row.json.")
    parser.add_argument(
        "--require-decision",
        action="store_true",
        help="Require decision.json with decision=apply before updating the tracker.",
    )
    return parser.parse_args(argv)


def load_tracker_row(path: Path) -> dict[str, str]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("tracker_row.json must contain a JSON object")
    return {str(key): str(value) for key, value in payload.items()}


def read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    return fieldnames, rows


def stable_key(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        row.get("company", "").strip().lower(),
        row.get("title", "").strip().lower(),
        row.get("source_url", "").strip().lower(),
    )


def append_tracker_row(workspace: Path, tracker_row_path: Path) -> tuple[str, bool]:
    tracker_csv = workspace / "tracker" / "applications.csv"
    if not tracker_csv.is_file():
        raise ValueError(f"Tracker CSV not found: {tracker_csv}")

    tracker_row = load_tracker_row(tracker_row_path)
    fieldnames, rows = read_csv_rows(tracker_csv)

    if not REQUIRED_COLUMNS.issubset(fieldnames):
        missing = sorted(REQUIRED_COLUMNS.difference(fieldnames))
        raise ValueError(f"Tracker CSV is missing required columns: {', '.join(missing)}")

    candidate_key = stable_key(tracker_row)
    if any(stable_key(existing_row) == candidate_key for existing_row in rows):
        return "⚠️ Tracker row skipped as duplicate", False

    filtered_row = {column: tracker_row.get(column, "") for column in fieldnames}
    with tracker_csv.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writerow(filtered_row)
    return "✅ Tracker row appended", True


def infer_job_slug_from_tracker_row(tracker_row_path: Path) -> str:
    return tracker_row_path.parent.name


def require_apply_decision(workspace: Path, job_slug: str) -> None:
    decision_path = workspace / "outputs" / job_slug / "decision.json"
    if not decision_path.is_file():
        raise ValueError(f"decision.json not found: {decision_path}")

    payload = json.loads(decision_path.read_text(encoding="utf-8"))
    decision = payload.get("decision")
    if decision != "apply":
        raise ValueError(
            f"Tracker update blocked by decision `{decision}`. Required decision is `apply`."
        )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    tracker_row_path = Path(args.tracker_row).resolve()

    try:
        if args.require_decision:
            job_slug = infer_job_slug_from_tracker_row(tracker_row_path)
            require_apply_decision(workspace, job_slug)
        message, added = append_tracker_row(workspace, tracker_row_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"❌ {exc}")
        return 1

    print(message)
    return 0 if added else 0


if __name__ == "__main__":
    raise SystemExit(main())
