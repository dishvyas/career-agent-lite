from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED_FILES = [
    "fit_report.md",
    "fit_report.json",
    "resume_changes.md",
    "resume_changes.json",
    "outreach.md",
    "tracker_row.json",
]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a compact human review bundle.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--job-slug", required=True, help="Job slug under outputs/.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite application_review.md if it already exists.",
    )
    return parser.parse_args(argv)


def require_file(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Required file not found: {path}")


def load_json(path: Path) -> dict:
    require_file(path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object in {path.name}")
    return payload


def render_list(items: list[str], empty_text: str = "None noted") -> str:
    cleaned = [str(item).strip() for item in items if str(item).strip()]
    if not cleaned:
        return f"- {empty_text}"
    return "\n".join(f"- {item}" for item in cleaned)


def render_tracker_table(tracker_row: dict[str, str]) -> str:
    rows = [
        ("company", tracker_row.get("company", "")),
        ("title", tracker_row.get("title", "")),
        ("status", tracker_row.get("status", "")),
        ("source_url", tracker_row.get("source_url", "")),
        ("notes", tracker_row.get("notes", "")),
        ("next_action", tracker_row.get("next_action", "")),
    ]
    lines = ["| Field | Value |", "| --- | --- |"]
    for field, value in rows:
        safe_value = str(value).replace("\n", " ").strip()
        lines.append(f"| {field} | {safe_value} |")
    return "\n".join(lines)


def build_review_markdown(
    workspace: Path,
    job_slug: str,
    fit_report_md: str,
    fit_report_json: dict,
    resume_changes_json: dict,
    outreach_md: str,
    tracker_row_json: dict,
) -> str:
    company = fit_report_json.get("company", "Unknown Company")
    title = fit_report_json.get("title", "Unknown Role")
    recommendation = fit_report_json.get("recommendation", "unknown")
    score = fit_report_json.get("score", "unknown")
    blockers = fit_report_json.get("blockers", [])
    gaps = fit_report_json.get("gaps", [])
    strengths = fit_report_json.get("strengths", [])
    confidence = fit_report_json.get("confidence")

    changed_sections = resume_changes_json.get("changed_sections", [])
    keywords_added = resume_changes_json.get("keywords_added", [])
    deemphasized = resume_changes_json.get("removed_or_deemphasized_sections", [])
    honesty_notes = resume_changes_json.get("honesty_notes", [])
    review_required = resume_changes_json.get("review_required", False)
    output_dir = workspace / "outputs" / job_slug

    verdict_lines = [
        f"- Recommendation: `{recommendation}`",
        f"- Fit score: `{score}`",
        f"- Hard blockers: {', '.join(blockers) if blockers else 'None'}",
        f"- Risk flags: {', '.join(gaps) if gaps else 'None noted'}",
        (
            f"- Confidence: `{confidence}`"
            if confidence is not None
            else "- Confidence: `not provided`"
        ),
    ]

    next_commands = "\n".join(
        [
            "```bash",
            "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py \\",
            f"  --workspace {workspace} \\",
            f"  --job-slug {job_slug} \\",
            "  --decision apply",
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py \\",
            f"  --workspace {workspace} \\",
            f"  --job-slug {job_slug} \\",
            "  --decision hold \\",
            '  --notes "Need to verify requirements"',
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py \\",
            f"  --workspace {workspace} \\",
            f"  --job-slug {job_slug} \\",
            "  --decision skip \\",
            '  --notes "Does not meet language requirement"',
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/validate_outputs.py \\",
            f"  --workspace {workspace} \\",
            f"  --job-slug {job_slug} \\",
            "  --workflow pipeline",
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/update_tracker.py \\",
            f"  --workspace {workspace} \\",
            f"  --tracker-row {output_dir / 'tracker_row.json'}",
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/promote_job.py \\",
            f"  --workspace {workspace} \\",
            f"  --job {workspace / 'jobs' / 'inbox' / f'{job_slug}.md'} \\",
            "  --status processed",
            "```",
        ]
    )

    return "\n".join(
        [
            f"# Application Review: {company} — {title}",
            "",
            "## Verdict",
            "",
            *verdict_lines,
            "",
            "## Why this role may fit",
            "",
            render_list(strengths, empty_text="See fit_report.md for rationale."),
            "",
            "Reference excerpt:",
            "",
            fit_report_md.strip(),
            "",
            "## Resume changes to review",
            "",
            (
                "- Changed sections: "
                f"{', '.join(changed_sections) if changed_sections else 'None noted'}"
            ),
            f"- Keywords added: {', '.join(keywords_added) if keywords_added else 'None noted'}",
            (
                "- Removed/deemphasized sections: "
                f"{', '.join(deemphasized) if deemphasized else 'None noted'}"
            ),
            f"- Honesty notes: {', '.join(honesty_notes) if honesty_notes else 'None noted'}",
            f"- Review required: `{review_required}`",
            "",
            "## Outreach draft",
            "",
            outreach_md.strip(),
            "",
            "## Tracker row preview",
            "",
            render_tracker_table(tracker_row_json),
            "",
            "## Human review checklist",
            "",
            "- [ ] Confirm hard blockers are accurate",
            "- [ ] Confirm resume changes are honest and defensible",
            "- [ ] Confirm no invented experience or inflated metrics",
            "- [ ] Confirm outreach message sounds natural",
            "- [ ] Confirm tracker row fields are correct",
            "- [ ] Decide apply / skip / hold",
            "",
            "## Decision command",
            "",
            "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py "
            f"--workspace {workspace} --job-slug {job_slug} --decision apply",
            (
                "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py "
                f'--workspace {workspace} --job-slug {job_slug} --decision hold --notes '
                '"Need to verify requirements"'
            ),
            (
                "./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py "
                f'--workspace {workspace} --job-slug {job_slug} --decision skip --notes '
                '"Does not meet language requirement"'
            ),
            "",
            "## Next commands",
            "",
            next_commands,
            "",
        ]
    )


def write_review(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(
            f"application_review.md already exists. Re-run with --force to overwrite: {path}"
        )
    path.write_text(content, encoding="utf-8")


def package_application(workspace: Path, job_slug: str, force: bool) -> tuple[list[str], bool]:
    output_dir = workspace / "outputs" / job_slug
    review_path = output_dir / "application_review.md"
    lines = [f"Output directory: {output_dir}"]

    try:
        for file_name in REQUIRED_FILES:
            require_file(output_dir / file_name)

        fit_report_md = (output_dir / "fit_report.md").read_text(encoding="utf-8")
        outreach_md = (output_dir / "outreach.md").read_text(encoding="utf-8")
        fit_report_json = load_json(output_dir / "fit_report.json")
        resume_changes_json = load_json(output_dir / "resume_changes.json")
        tracker_row_json = load_json(output_dir / "tracker_row.json")

        review_markdown = build_review_markdown(
            workspace=workspace,
            job_slug=job_slug,
            fit_report_md=fit_report_md,
            fit_report_json=fit_report_json,
            resume_changes_json=resume_changes_json,
            outreach_md=outreach_md,
            tracker_row_json=tracker_row_json,
        )
        write_review(review_path, review_markdown, force=force)
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError) as exc:
        return [*lines, f"❌ {exc}"], False

    lines.append(f"✅ Wrote review bundle: {review_path}")
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = package_application(workspace, args.job_slug, args.force)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
