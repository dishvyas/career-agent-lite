from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a real workspace from workspace_template.")
    parser.add_argument("--target", required=True, help="Path for the new workspace.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Remove and recreate the target directory if it already exists.",
    )
    return parser.parse_args(argv)


def template_path() -> Path:
    return Path(__file__).resolve().parents[1] / "workspace_template"


def is_non_empty_directory(path: Path) -> bool:
    return path.is_dir() and any(path.iterdir())


def init_workspace(target: Path, force: bool) -> tuple[list[str], bool]:
    source = template_path()
    lines = [f"Template: {source}", f"Target: {target}"]

    try:
        if target.exists():
            if is_non_empty_directory(target) and not force:
                raise FileExistsError(
                    f"Target already exists and is non-empty. Re-run with --force: {target}"
                )
            shutil.rmtree(target)

        shutil.copytree(source, target)
    except (FileExistsError, OSError) as exc:
        return [*lines, f"❌ {exc}"], False

    lines.extend(
        [
            f"✅ Workspace created: {target}",
            "Suggested next commands:",
            (
                "./.venv/bin/python tools/career_agent_lite/scripts/doctor.py "
                f"--workspace {target}"
            ),
            f"Edit {target / 'cv.md'}, {target / 'profile.yml'}, and {target / 'constraints.md'}",
            (
                "./.venv/bin/python tools/career_agent_lite/scripts/scan_portals.py "
                f"--workspace {target}"
            ),
        ]
    )
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    target = Path(args.target).resolve()
    lines, ok = init_workspace(target, args.force)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
