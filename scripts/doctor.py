from __future__ import annotations

import argparse
from pathlib import Path

REQUIRED_FILES = [
    "cv.md",
    "profile.yml",
    "positioning.md",
    "constraints.md",
    "project_bank.md",
    "story_bank.md",
    "resume_rules.md",
    "portals.yml",
    "tracker/applications.csv",
    "tracker/followups.csv",
]

REQUIRED_DIRECTORIES = [
    "jobs/inbox",
    "jobs/processed",
    "outputs",
    "tracker",
]


def inspect_workspace(workspace: Path) -> tuple[list[str], list[str]]:
    missing_files = [path for path in REQUIRED_FILES if not (workspace / path).is_file()]
    missing_directories = [path for path in REQUIRED_DIRECTORIES if not (workspace / path).is_dir()]
    return missing_files, missing_directories


def build_report(workspace: Path) -> tuple[list[str], bool]:
    missing_files, missing_directories = inspect_workspace(workspace)
    lines = [f"Workspace: {workspace}"]

    if workspace.is_dir():
        lines.append("✅ Workspace directory exists")
    else:
        lines.append("❌ Workspace directory is missing")
        return lines, False

    if missing_files:
        lines.append("❌ Missing files:")
        lines.extend(f"  - {path}" for path in missing_files)
    else:
        lines.append("✅ Required files present")

    if missing_directories:
        lines.append("❌ Missing directories:")
        lines.extend(f"  - {path}" for path in missing_directories)
    else:
        lines.append("✅ Required directories present")

    ok = not missing_files and not missing_directories
    if ok:
        lines.append("✅ Workspace doctor passed")
    else:
        lines.append("⚠️ Workspace doctor found missing required paths")
    return lines, ok


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a Career Agent Lite workspace.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace to validate.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    lines, ok = build_report(workspace)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
