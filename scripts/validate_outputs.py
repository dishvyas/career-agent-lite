from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

SUPPORTED_WORKFLOWS = {"evaluate", "tailor", "outreach", "pipeline"}
MARKDOWN_REQUIREMENTS = {
    "fit_report.md": ["# Fit Report", "## Score", "## Blockers", "## Recommendation"],
    "resume_changes.md": ["# Resume Changes", "## Summary Changes", "## Bullet Changes"],
    "outreach.md": ["# Outreach", "## Draft", "## Review Checklist"],
}
WORKFLOW_REQUIREMENTS = {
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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate Career Agent Lite output files.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--job-slug", required=True, help="Job slug under outputs/.")
    parser.add_argument("--workflow", required=True, choices=sorted(SUPPORTED_WORKFLOWS))
    return parser.parse_args(argv)


def load_tracker_schema(module_root: Path) -> dict[str, Any]:
    schema_path = module_root / "shared" / "schemas" / "tracker_row.schema.json"
    return json.loads(schema_path.read_text(encoding="utf-8"))


def load_schema(module_root: Path, file_name: str) -> dict[str, Any]:
    schema_path = module_root / "shared" / "schemas" / file_name
    return json.loads(schema_path.read_text(encoding="utf-8"))


def validate_markdown_file(path: Path, expected_headings: list[str]) -> list[str]:
    issues = []
    if not path.exists():
        return [f"❌ Missing file: {path.name}"]

    content = path.read_text(encoding="utf-8").strip()
    if not content:
        return [f"❌ Empty file: {path.name}"]

    for heading in expected_headings:
        if heading not in content:
            issues.append(f"❌ Missing heading `{heading}` in {path.name}")
    if not issues:
        issues.append(f"✅ Valid markdown output: {path.name}")
    return issues


def validate_json_against_schema(path: Path, schema: dict[str, Any]) -> list[str]:
    issues = []
    if not path.exists():
        return [f"❌ Missing file: {path.name}"]

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"❌ Invalid JSON in {path.name}: {exc}"]

    if not isinstance(payload, dict):
        return [f"❌ JSON root must be an object in {path.name}"]

    for field in schema.get("required", []):
        value = payload.get(field)
        if value is None:
            issues.append(f"❌ Missing required field `{field}` in {path.name}")
            continue
        field_schema = schema.get("properties", {}).get(field, {})
        field_issues = validate_field_value(field, value, field_schema, path.name)
        issues.extend(field_issues)

    for field_name, field_schema in schema.get("properties", {}).items():
        if field_name not in payload:
            continue
        issues.extend(
            validate_field_value(field_name, payload[field_name], field_schema, path.name)
        )

    if not issues:
        issues.append(f"✅ Valid JSON output: {path.name}")
    return issues


def validate_field_value(
    field_name: str, value: Any, field_schema: dict[str, Any], file_name: str
) -> list[str]:
    issues = []
    expected_type = field_schema.get("type")

    if expected_type == "string":
        if not isinstance(value, str) or not value.strip():
            issues.append(f"❌ Field `{field_name}` must be a non-empty string in {file_name}")
        if field_schema.get("format") == "uri" and isinstance(value, str):
            parsed = urlparse(value)
            if not parsed.scheme or not parsed.netloc:
                issues.append(f"❌ Invalid URI in field `{field_name}` in {file_name}")
    elif expected_type == "integer":
        if isinstance(value, bool) or not isinstance(value, int):
            issues.append(f"❌ Field `{field_name}` must be an integer in {file_name}")
        else:
            minimum = field_schema.get("minimum")
            maximum = field_schema.get("maximum")
            if minimum is not None and value < minimum:
                issues.append(f"❌ Field `{field_name}` must be >= {minimum} in {file_name}")
            if maximum is not None and value > maximum:
                issues.append(f"❌ Field `{field_name}` must be <= {maximum} in {file_name}")
    elif expected_type == "boolean":
        if not isinstance(value, bool):
            issues.append(f"❌ Field `{field_name}` must be a boolean in {file_name}")
    elif expected_type == "array":
        if not isinstance(value, list):
            issues.append(f"❌ Field `{field_name}` must be an array in {file_name}")
        else:
            item_schema = field_schema.get("items", {})
            item_type = item_schema.get("type")
            if item_type == "string":
                if any(not isinstance(item, str) for item in value):
                    issues.append(
                        f"❌ Field `{field_name}` must contain only strings in {file_name}"
                    )

    allowed_values = field_schema.get("enum")
    if allowed_values is not None and value not in allowed_values:
        issues.append(
            f"❌ Field `{field_name}` must be one of {allowed_values} in {file_name}"
        )

    return issues


def validate_workflow_outputs(
    workspace: Path, job_slug: str, workflow: str
) -> tuple[list[str], bool]:
    output_dir = workspace / "outputs" / job_slug
    lines = [f"Output directory: {output_dir}"]
    ok = True

    if not output_dir.is_dir():
        return [*lines, "❌ Output directory is missing"], False

    module_root = Path(__file__).resolve().parents[1]
    schemas = {
        "tracker_row.json": load_schema(module_root, "tracker_row.schema.json"),
        "fit_report.json": load_schema(module_root, "fit_report.schema.json"),
        "resume_changes.json": load_schema(module_root, "resume_changes.schema.json"),
    }

    for file_name in WORKFLOW_REQUIREMENTS[workflow]:
        file_path = output_dir / file_name
        if file_name.endswith(".md"):
            result_lines = validate_markdown_file(file_path, MARKDOWN_REQUIREMENTS[file_name])
        else:
            result_lines = validate_json_against_schema(file_path, schemas[file_name])
        lines.extend(result_lines)
        if any(line.startswith("❌") for line in result_lines):
            ok = False

    if ok:
        lines.append("✅ Output validation passed")
    else:
        lines.append("⚠️ Output validation found issues")
    return lines, ok


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = validate_workflow_outputs(workspace, args.job_slug, args.workflow)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
