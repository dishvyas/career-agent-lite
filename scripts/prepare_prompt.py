from __future__ import annotations

import argparse
from pathlib import Path

SUPPORTED_WORKFLOWS = {"audit", "evaluate", "tailor", "outreach", "pipeline"}
WORKSPACE_CONTEXT_FILES = [
    "cv.md",
    "profile.yml",
    "positioning.md",
    "constraints.md",
    "project_bank.md",
    "story_bank.md",
    "resume_rules.md",
]
RUBRIC_FILES = [
    "shared/rubrics/scoring.md",
    "shared/rubrics/blocker_rules.md",
]
WORKFLOW_OUTPUTS = {
    "audit": ["audit_notes.md"],
    "evaluate": ["fit_report.md", "fit_report.json"],
    "tailor": ["resume_changes.md", "resume_changes.json"],
    "outreach": ["outreach.md"],
    "pipeline": [
        "fit_report.md",
        "fit_report.json",
        "resume_changes.md",
        "resume_changes.json",
        "outreach.md",
        "tracker_row.json",
    ],
}
MARKDOWN_CONTRACTS = {
    "fit_report.md": ["# Fit Report", "## Score", "## Blockers", "## Recommendation"],
    "resume_changes.md": ["# Resume Changes", "## Summary Changes", "## Bullet Changes"],
    "outreach.md": ["# Outreach", "## Draft", "## Review Checklist"],
}
JSON_CONTRACTS = {
    "fit_report.json": {
        "required_fields": ["company", "title", "score", "blockers", "recommendation"],
        "optional_fields": ["strengths", "gaps"],
        "rules": [
            "`score` must be an integer from 0 to 10.",
            "`blockers` must be an array; use `[]` when there are none.",
            "`recommendation` must be one of `pursue`, `pursue_with_caution`, `skip`.",
        ],
    },
    "resume_changes.json": {
        "required_fields": ["role_target", "company", "review_required"],
        "optional_fields": [
            "source_job_file",
            "positioning_angle",
            "changed_sections",
            "removed_or_deemphasized_sections",
            "keywords_added",
            "honesty_notes",
        ],
        "rules": [
            "`review_required` must be a boolean.",
            "Use empty arrays or empty strings when data is unavailable.",
        ],
    },
    "tracker_row.json": {
        "required_fields": ["company", "title", "status", "source_url"],
        "optional_fields": ["notes", "next_action"],
        "rules": [
            "`source_url` must be a non-empty URL string.",
            "Use empty strings for optional fields when data is unavailable.",
        ],
    },
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare a self-contained agent prompt.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--workflow", required=True, choices=sorted(SUPPORTED_WORKFLOWS))
    parser.add_argument("--job", help="Path to a job markdown file. Optional only for audit.")
    return parser.parse_args(argv)


def slug_from_job_path(job_path: Path | None, workflow: str) -> str:
    if workflow == "audit":
        return "audit"
    if job_path is None:
        raise ValueError("A job file is required for this workflow.")
    return job_path.stem


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_context_sections(workspace: Path) -> list[tuple[str, str]]:
    sections = []
    for relative_path in WORKSPACE_CONTEXT_FILES:
        file_path = workspace / relative_path
        sections.append((relative_path, read_text(file_path)))
    return sections


def load_shared_sections(module_root: Path, workflow: str) -> list[tuple[str, str]]:
    sections = [
        ("shared/career_engine.md", read_text(module_root / "shared" / "career_engine.md")),
        (
            f"shared/workflows/{workflow}.md",
            read_text(module_root / "shared" / "workflows" / f"{workflow}.md"),
        ),
    ]
    for relative_path in RUBRIC_FILES:
        sections.append((relative_path, read_text(module_root / relative_path)))
    return sections


def output_file_name(workflow: str, job_slug: str) -> str:
    if workflow == "audit":
        return "audit-context.md"
    return f"{workflow}-{job_slug}.md"


def output_directory_instruction(workspace: Path, job_slug: str, workflow: str) -> Path:
    if workflow == "audit":
        return workspace / "outputs" / "audit"
    return workspace / "outputs" / job_slug


def build_output_instructions(workspace: Path, workflow: str, job_slug: str) -> str:
    output_dir = output_directory_instruction(workspace, job_slug, workflow)
    expected_files = WORKFLOW_OUTPUTS[workflow]
    lines = [
        "## Output Instructions",
        "",
        f"Write your output files under `{output_dir}`.",
        "Create the directory if it does not already exist.",
        "",
        "Required files:",
    ]
    lines.extend(f"- `{file_name}`" for file_name in expected_files)
    lines.extend(
        [
            "",
            "## Output Contract",
            "",
            "Do not rename files, headings, or JSON fields.",
            "Use empty arrays or empty strings when data is unavailable.",
            "Use exact enum values when listed.",
            "If a score is required, it must be an integer.",
            "",
            "Required file contracts:",
        ]
    )
    for file_name in expected_files:
        lines.append(f"- `{file_name}`")
        if file_name in MARKDOWN_CONTRACTS:
            lines.append("  Required headings:")
            lines.extend(f"  - `{heading}`" for heading in MARKDOWN_CONTRACTS[file_name])
        if file_name in JSON_CONTRACTS:
            contract = JSON_CONTRACTS[file_name]
            lines.append("  Required JSON fields:")
            lines.extend(f"  - `{field}`" for field in contract["required_fields"])
            if contract["optional_fields"]:
                lines.append("  Optional JSON fields:")
                lines.extend(f"  - `{field}`" for field in contract["optional_fields"])
            lines.append("  Rules:")
            lines.extend(f"  - {rule}" for rule in contract["rules"])
        lines.append("")
    lines.extend(
        [
            "Use concise, reviewable output.",
            "Do not invent experience or claims.",
            "Keep human review mandatory before anything is used externally.",
        ]
    )
    return "\n".join(lines)


def build_prompt(
    workspace: Path,
    module_root: Path,
    workflow: str,
    job_path: Path | None,
) -> str:
    job_slug = slug_from_job_path(job_path, workflow)
    prompt_title = f"# Career Agent Lite Prompt: {workflow}"
    intro_lines = [
        prompt_title,
        "",
        "Follow the shared workflow and rubrics below.",
        "Check blockers first.",
        "Do not invent any experience, metrics, tools, or credentials.",
        "",
    ]

    sections = []
    for label, content in load_shared_sections(module_root, workflow):
        sections.extend([f"## Source: {label}", "", content, ""])

    for label, content in load_context_sections(workspace):
        sections.extend([f"## Candidate Context: {label}", "", content, ""])

    if job_path is not None:
        sections.extend(["## Job Context", "", read_text(job_path), ""])
    elif workflow == "audit":
        sections.extend(
            [
                "## Job Context",
                "",
                (
                    "No job file was provided for audit. Focus on candidate readiness "
                    "and evidence gaps."
                ),
                "",
            ]
        )

    sections.append(build_output_instructions(workspace, workflow, job_slug))
    return "\n".join(intro_lines + sections).strip() + "\n"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    module_root = Path(__file__).resolve().parents[1]
    workspace = Path(args.workspace).resolve()
    job_path = Path(args.job).resolve() if args.job else None

    if args.workflow != "audit" and job_path is None:
        raise SystemExit("A --job path is required for non-audit workflows.")

    if job_path is not None and not job_path.is_file():
        raise SystemExit(f"Job file not found: {job_path}")

    job_slug = slug_from_job_path(job_path, args.workflow)
    prompts_dir = workspace / "outputs" / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    prompt_path = prompts_dir / output_file_name(args.workflow, job_slug)
    prompt_text = build_prompt(workspace, module_root, args.workflow, job_path)
    prompt_path.write_text(prompt_text, encoding="utf-8")
    print(prompt_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
