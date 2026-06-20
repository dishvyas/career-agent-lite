from __future__ import annotations

import argparse
import csv
import json
from datetime import UTC, datetime
from pathlib import Path

FOLLOWUP_COLUMNS = [
    "company",
    "role_title",
    "source_url",
    "status",
    "next_action",
    "next_action_date",
    "notes",
    "job_slug",
    "updated_at",
]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create or update a follow-up row.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--job-slug", required=True, help="Job slug under outputs/.")
    parser.add_argument("--next-action", help="Optional next action text.")
    parser.add_argument("--next-action-date", help="Optional next action date in YYYY-MM-DD.")
    parser.add_argument("--notes", help="Optional notes override.")
    parser.add_argument(
        "--mark-applied",
        action="store_true",
        help="Mark decision=apply as status=applied after the application is actually submitted.",
    )
    return parser.parse_args(argv)


def load_json(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return payload


def ensure_followups_csv(path: Path) -> None:
    if path.is_file():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FOLLOWUP_COLUMNS)
        writer.writeheader()


def read_followups(path: Path) -> list[dict[str, str]]:
    ensure_followups_csv(path)
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def write_followups(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FOLLOWUP_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def stable_key(row: dict[str, str]) -> tuple[str, str, str]:
    return (
        row.get("company", "").strip().lower(),
        row.get("role_title", "").strip().lower(),
        row.get("source_url", "").strip().lower(),
    )


def determine_status(decision: str, mark_applied: bool) -> str:
    if decision == "hold":
        return "hold"
    if decision == "skip":
        return "skipped"
    if decision == "apply" and mark_applied:
        return "applied"
    if decision == "apply":
        raise ValueError(
            "decision=apply requires --mark-applied after the application has been submitted."
        )
    raise ValueError(f"Unsupported decision value: {decision}")


def build_followup_row(
    job_slug: str,
    decision_payload: dict,
    tracker_row_payload: dict,
    next_action: str | None,
    next_action_date: str | None,
    notes: str | None,
    mark_applied: bool,
) -> dict[str, str]:
    decision = str(decision_payload.get("decision", "")).strip()
    status = determine_status(decision, mark_applied)
    return {
        "company": str(tracker_row_payload.get("company", "")).strip(),
        "role_title": str(tracker_row_payload.get("title", "")).strip(),
        "source_url": str(tracker_row_payload.get("source_url", "")).strip(),
        "status": status,
        "next_action": next_action or str(tracker_row_payload.get("next_action", "")).strip(),
        "next_action_date": next_action_date or "",
        "notes": notes if notes is not None else str(decision_payload.get("notes", "")).strip(),
        "job_slug": job_slug,
        "updated_at": datetime.now(UTC).isoformat(),
    }


def sync_followup(
    workspace: Path,
    job_slug: str,
    next_action: str | None,
    next_action_date: str | None,
    notes: str | None,
    mark_applied: bool,
) -> tuple[list[str], bool]:
    output_dir = workspace / "outputs" / job_slug
    decision_path = output_dir / "decision.json"
    tracker_row_path = output_dir / "tracker_row.json"
    followups_path = workspace / "tracker" / "followups.csv"
    lines = [f"Workspace: {workspace}", f"Job slug: {job_slug}"]

    try:
        if not decision_path.is_file():
            raise FileNotFoundError(f"decision.json not found: {decision_path}")
        if not tracker_row_path.is_file():
            raise FileNotFoundError(f"tracker_row.json not found: {tracker_row_path}")

        decision_payload = load_json(decision_path)
        tracker_row_payload = load_json(tracker_row_path)
        row = build_followup_row(
            job_slug=job_slug,
            decision_payload=decision_payload,
            tracker_row_payload=tracker_row_payload,
            next_action=next_action,
            next_action_date=next_action_date,
            notes=notes,
            mark_applied=mark_applied,
        )

        rows = read_followups(followups_path)
        row_key = stable_key(row)
        replaced = False
        for index, existing in enumerate(rows):
            if stable_key(existing) == row_key:
                rows[index] = row
                replaced = True
                break
        if not replaced:
            rows.append(row)
        write_followups(followups_path, rows)
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError) as exc:
        return [*lines, f"❌ {exc}"], False

    action = "updated" if replaced else "created"
    lines.append(f"✅ Follow-up row {action}: {followups_path}")
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = sync_followup(
        workspace=workspace,
        job_slug=args.job_slug,
        next_action=args.next_action,
        next_action_date=args.next_action_date,
        notes=args.notes,
        mark_applied=args.mark_applied,
    )
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
