from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

PIPELINE_FILES = [
    "fit_report.md",
    "fit_report.json",
    "resume_changes.md",
    "resume_changes.json",
    "outreach.md",
    "tracker_row.json",
]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print a lightweight workspace summary.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    return parser.parse_args(argv)


def count_markdown_jobs(path: Path) -> int:
    return len(list(path.glob("*.md"))) if path.is_dir() else 0


def output_directories(outputs_dir: Path) -> list[Path]:
    if not outputs_dir.is_dir():
        return []
    return sorted(
        path for path in outputs_dir.iterdir() if path.is_dir() and path.name != "prompts"
    )


def count_prompts(outputs_dir: Path) -> int:
    prompts_dir = outputs_dir / "prompts"
    return len(list(prompts_dir.glob("*.md"))) if prompts_dir.is_dir() else 0


def decision_counts(output_dirs: list[Path]) -> dict[str, int]:
    counts = {"apply": 0, "hold": 0, "skip": 0, "invalid": 0}
    for output_dir in output_dirs:
        decision_path = output_dir / "decision.json"
        if not decision_path.is_file():
            continue
        try:
            payload = json.loads(decision_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            counts["invalid"] += 1
            continue
        decision = payload.get("decision")
        if decision in {"apply", "hold", "skip"}:
            counts[decision] += 1
        else:
            counts["invalid"] += 1
    return counts


def count_tracker_rows(workspace: Path) -> int:
    tracker_path = workspace / "tracker" / "applications.csv"
    if not tracker_path.is_file():
        return 0
    with tracker_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        rows = list(reader)
    return max(len(rows) - 1, 0)


def read_followup_rows(workspace: Path) -> list[dict[str, str]]:
    followups_path = workspace / "tracker" / "followups.csv"
    if not followups_path.is_file():
        return []
    with followups_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def summarize_outputs(output_dirs: list[Path]) -> dict[str, int]:
    summary = {
        "output_dirs": len(output_dirs),
        "validated_pipeline_outputs": 0,
        "missing_review_bundle": 0,
        "missing_decision": 0,
    }
    for output_dir in output_dirs:
        has_pipeline = all((output_dir / file_name).is_file() for file_name in PIPELINE_FILES)
        if has_pipeline:
            summary["validated_pipeline_outputs"] += 1
        if not (output_dir / "application_review.md").is_file():
            summary["missing_review_bundle"] += 1
        if not (output_dir / "decision.json").is_file():
            summary["missing_decision"] += 1
    return summary


def build_status_report(workspace: Path) -> tuple[list[str], bool]:
    lines = [f"Workspace: {workspace}", ""]
    if not workspace.is_dir():
        return [*lines, "❌ Workspace directory is missing"], False

    inbox_count = count_markdown_jobs(workspace / "jobs" / "inbox")
    processed_count = count_markdown_jobs(workspace / "jobs" / "processed")
    outputs_dir = workspace / "outputs"
    prompt_count = count_prompts(outputs_dir)
    output_dirs = output_directories(outputs_dir)
    output_summary = summarize_outputs(output_dirs)
    decisions = decision_counts(output_dirs)
    tracker_rows = count_tracker_rows(workspace)
    followup_rows = read_followup_rows(workspace)
    followup_hold = sum(1 for row in followup_rows if row.get("status") == "hold")
    followup_applied = sum(1 for row in followup_rows if row.get("status") == "applied")
    followup_skipped = sum(1 for row in followup_rows if row.get("status") == "skipped")
    followup_with_date = sum(1 for row in followup_rows if row.get("next_action_date", "").strip())

    lines.extend(
        [
            "Jobs:",
            f"✅ Inbox jobs: {inbox_count}",
            f"✅ Processed jobs: {processed_count}",
            "",
            "Prompts:",
            f"✅ Prepared prompts: {prompt_count}",
            "",
            "Outputs:",
            f"✅ Output directories: {output_summary['output_dirs']}",
            (
                "✅ Fully validated-looking pipeline outputs: "
                f"{output_summary['validated_pipeline_outputs']}"
            ),
            f"⚠️ Missing review bundle: {output_summary['missing_review_bundle']}",
            f"⚠️ Missing decision: {output_summary['missing_decision']}",
            "",
            "Decisions:",
            f"✅ Apply: {decisions['apply']}",
            f"⚠️ Hold: {decisions['hold']}",
            f"⏭️ Skip: {decisions['skip']}",
            f"❌ Invalid/unreadable: {decisions['invalid']}",
            "",
            "Tracker:",
            f"✅ Application rows: {tracker_rows}",
            "",
            "Follow-ups:",
            f"✅ Follow-up rows: {len(followup_rows)}",
            f"⚠️ Hold: {followup_hold}",
            f"✅ Applied: {followup_applied}",
            f"⏭️ Skipped: {followup_skipped}",
            f"✅ With next_action_date: {followup_with_date}",
        ]
    )
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = build_status_report(workspace)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
