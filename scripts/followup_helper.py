from __future__ import annotations

import argparse
import csv
from pathlib import Path

STATUSES = ["hold", "applied", "skipped"]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Show grouped follow-up rows.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--due-before", help="Optional YYYY-MM-DD cutoff for due actions.")
    return parser.parse_args(argv)


def read_followups(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def is_due(row: dict[str, str], due_before: str | None) -> bool:
    due_date = row.get("next_action_date", "").strip()
    return bool(due_before and due_date and due_date <= due_before)


def render_status_group(
    status: str, rows: list[dict[str, str]], due_before: str | None
) -> list[str]:
    lines = [f"{status.title()}: {len(rows)}"]
    if status == "skipped":
        reasons = [row.get("notes", "").strip() for row in rows if row.get("notes", "").strip()]
        if reasons:
            lines.extend(f"- {reason}" for reason in reasons)
        return lines

    for row in rows:
        marker = " !due" if is_due(row, due_before) else ""
        role = row.get("role_title", "").strip()
        company = row.get("company", "").strip()
        next_action = row.get("next_action", "").strip() or "No next action"
        next_action_date = row.get("next_action_date", "").strip() or "No date"
        notes = row.get("notes", "").strip()
        lines.append(f"- {company} | {role} | {next_action} | {next_action_date}{marker}")
        if status == "hold" and notes:
            lines.append(f"  notes: {notes}")
    return lines


def build_followup_report(workspace: Path, due_before: str | None) -> tuple[list[str], bool]:
    followups_path = workspace / "tracker" / "followups.csv"
    if not followups_path.is_file():
        return [f"Workspace: {workspace}", "⚠️ No followups.csv found yet."], True

    rows = read_followups(followups_path)
    lines = [f"Workspace: {workspace}", ""]
    for status in STATUSES:
        grouped = [row for row in rows if row.get("status", "").strip() == status]
        lines.extend(render_status_group(status, grouped, due_before))
        lines.append("")
    return lines[:-1], True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = build_followup_report(workspace, args.due_before)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
