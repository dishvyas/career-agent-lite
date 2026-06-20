from __future__ import annotations

import argparse
import json
from pathlib import Path

SUPPORTED_STATUSES = {"processed"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Move a reviewed job into processed state.")
    parser.add_argument("--workspace", required=True, help="Path to the workspace.")
    parser.add_argument("--job", required=True, help="Path to a job markdown file.")
    parser.add_argument("--job-slug", help="Job slug under outputs/.")
    parser.add_argument("--status", required=True, choices=sorted(SUPPORTED_STATUSES))
    parser.add_argument(
        "--require-decision",
        action="store_true",
        help="Require decision.json before promoting a job.",
    )
    return parser.parse_args(argv)


def infer_job_slug(job_path: Path, explicit_job_slug: str | None = None) -> str:
    if explicit_job_slug:
        return explicit_job_slug
    return job_path.stem


def require_promotion_decision(workspace: Path, job_slug: str) -> str:
    decision_path = workspace / "outputs" / job_slug / "decision.json"
    if not decision_path.is_file():
        raise ValueError(f"decision.json not found: {decision_path}")

    payload = json.loads(decision_path.read_text(encoding="utf-8"))
    decision = payload.get("decision")
    if decision == "hold":
        raise ValueError("Promotion blocked by decision `hold`.")
    if decision not in {"apply", "skip"}:
        raise ValueError(f"Promotion blocked by unsupported decision `{decision}`.")
    return decision


def promote_job(
    workspace: Path,
    job_path: Path,
    status: str,
    require_decision: bool = False,
    job_slug: str | None = None,
) -> tuple[list[str], bool]:
    lines = [f"Workspace: {workspace}", f"Job: {job_path}"]

    if status != "processed":
        return [*lines, f"❌ Unsupported status: {status}"], False
    if not job_path.is_file():
        return [*lines, "❌ Source job file does not exist"], False
    if require_decision:
        resolved_job_slug = infer_job_slug(job_path, job_slug)
        decision = require_promotion_decision(workspace, resolved_job_slug)
        lines.append(f"✅ Decision gate passed: {decision}")

    destination = workspace / "jobs" / "processed" / job_path.name
    if destination.exists():
        return [*lines, f"❌ Processed job already exists: {destination.name}"], False

    destination.parent.mkdir(parents=True, exist_ok=True)
    job_path.rename(destination)
    lines.append(f"✅ Job moved to processed: {destination}")
    return lines, True


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workspace = Path(args.workspace).resolve()
    job_path = Path(args.job).resolve()
    try:
        lines, ok = promote_job(
            workspace,
            job_path,
            args.status,
            require_decision=args.require_decision,
            job_slug=args.job_slug,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"❌ {exc}")
        return 1
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
