# Career Agent Lite

Career Agent Lite is a local-first workflow kit for evaluating jobs, tailoring application materials, and tracking decisions with coding agents such as Codex, Claude Code, or Gemini CLI. It gives you a shared workspace, deterministic helper scripts, and strict output contracts so the agent work stays reviewable instead of turning into a black box.

It does not auto-apply, does not send outreach for you, and does not require API keys inside this tool. The workflow is intentionally human-in-the-loop: you review outputs, record a decision, and only then update tracker state.

This folder is intentionally separate from the main FastAPI project. The API in this repo is a backend system for AI-assisted application tailoring. Career Agent Lite is the lighter file-and-script workflow for collecting jobs, organizing candidate context, and guiding external coding agents with consistent instructions.

## What Is Included

- Shared workflow guidance in `shared/`
- Agent adapters in `adapters/`
- A starter candidate workspace in `workspace_template/`
- Deterministic local scripts in `scripts/`

## Project Story

For the deeper architecture narrative, dry-run lessons, and resume/interview framing, see [docs/project_story.md](docs/project_story.md).

## Quick-Start Demo Flow

This is the fastest way to see the tool end to end without live ATS scanning:

1. Create a workspace copy from the template:
```bash
./.venv/bin/python tools/career_agent_lite/scripts/init_workspace.py \
  --target ./career_workspace
```
2. Validate the workspace:
```bash
./.venv/bin/python tools/career_agent_lite/scripts/doctor.py \
  --workspace ./career_workspace
```
3. Copy in the fictional demo job:
```bash
cp tools/career_agent_lite/examples/demo_job.md \
  ./career_workspace/jobs/inbox/demo-job.md
```
4. Prepare a pipeline prompt:
```bash
./.venv/bin/python tools/career_agent_lite/scripts/prepare_prompt.py \
  --workspace ./career_workspace \
  --job ./career_workspace/jobs/inbox/demo-job.md \
  --workflow pipeline
```
5. Run your agent manually with the generated prompt under `./career_workspace/outputs/prompts/`.
6. Save the requested files under `./career_workspace/outputs/demo-job/`.
7. Validate and package the result:
```bash
./.venv/bin/python tools/career_agent_lite/scripts/validate_outputs.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --workflow pipeline

./.venv/bin/python tools/career_agent_lite/scripts/package_application.py \
  --workspace ./career_workspace \
  --job-slug demo-job
```

For the full walkthrough, see [examples/demo_flow.md](examples/demo_flow.md).

## Using With Codex

Point Codex at this folder and start with the adapter at `adapters/codex/AGENTS.md`. That file tells Codex to read `shared/career_engine.md` first, use the shared workflows and rubrics as source of truth, check blockers before deeper work, and keep human review mandatory.

## Workspace Layout

The template workspace stores:

- candidate source material in `cv.md`, `profile.yml`, `positioning.md`, `constraints.md`, `project_bank.md`, `story_bank.md`, and `resume_rules.md`
- scan configuration in `portals.yml`
- discovered jobs in `jobs/inbox/`
- future reviewed jobs in `jobs/processed/`
- future generated artifacts in `outputs/`
- application tracking in `tracker/applications.csv`
- follow-up tracking in `tracker/followups.csv`

## Privacy And Local Workspace Safety

- `workspace_template/` is safe to commit because it contains only placeholder and example-safe content.
- Real workspaces such as `./career_workspace` may contain private CV data, profile notes, job descriptions, outreach drafts, decisions, and tracker history.
- Real workspaces should stay untracked in git.
- Career Agent Lite does not handle API keys or account tokens.
- Codex, Claude, and Gemini authentication are handled by their own CLIs and accounts outside this tool.

## Privacy Note

Career Agent Lite is designed so your candidate context, job files, prompts, drafts, and tracker history live in local files you control. The tool itself does not submit applications, send emails, or store your data in a hosted service.

## Initialize A Real Workspace

Create a real working copy from the template:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/init_workspace.py \
  --target ./career_workspace
```

Use `--force` only when you intentionally want to replace an existing workspace.
The real-use recommendation is to work from `./career_workspace`, not directly inside `workspace_template/`.

## Check Workspace Status

Print a lightweight workspace summary:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/workspace_status.py \
  --workspace ./career_workspace
```

This shows inbox and processed job counts, prepared prompts, output directory progress, decisions, and tracker row counts.

## Demo Examples

For a live-demo path that avoids ATS dependencies, use:

- `examples/demo_job.md`
- `examples/demo_flow.md`

`prepare_prompt.py` already accepts any job path, but the cleanest demo is to copy `examples/demo_job.md` into your workspace inbox first.

## Run `doctor.py`

Validate a workspace layout:

```bash
python tools/career_agent_lite/scripts/doctor.py \
  --workspace tools/career_agent_lite/workspace_template
```

The doctor script checks required files and directories, prints clear status markers, and exits non-zero if anything is missing.

## Run `scan_portals.py`

Fetch public jobs from supported ATS platforms and write normalized markdown files into `jobs/inbox/`:

```bash
python tools/career_agent_lite/scripts/scan_portals.py \
  --workspace tools/career_agent_lite/workspace_template
```

Supported ATS sources in this MVP:

- Lever
- Greenhouse
- Ashby

## Prepare A Prompt

Build a single prompt file for a workflow and job:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/prepare_prompt.py \
  --workspace tools/career_agent_lite/workspace_template \
  --job tools/career_agent_lite/workspace_template/jobs/inbox/example-job.md \
  --workflow evaluate
```

Supported workflows:

- `audit`
- `evaluate`
- `tailor`
- `outreach`
- `pipeline`

The prompt is written under `outputs/prompts/` and tells the agent where to place output files for the selected workflow.
For `evaluate`, `tailor`, and `pipeline`, the prompt now asks for both human-readable Markdown and machine-checkable JSON companion files.

## Validate Outputs

Check that agent-written output files exist and follow the expected minimum structure:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/validate_outputs.py \
  --workspace tools/career_agent_lite/workspace_template \
  --job-slug example-company-backend-engineer-123 \
  --workflow pipeline
```

This validates required markdown files, required JSON companion files, and `tracker_row.json` before you update the tracker.

## Package The Review Bundle

Create a compact human approval artifact from validated pipeline outputs:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/package_application.py \
  --workspace tools/career_agent_lite/workspace_template \
  --job-slug example-company-backend-engineer-123
```

This writes `application_review.md` under `outputs/<job-slug>/`. It is meant to be the human review artifact before tracker update or job promotion. Re-run with `--force` only if you intentionally want to overwrite an existing review bundle.

## Record A Decision

Record the human decision after reviewing `application_review.md`:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py \
  --workspace tools/career_agent_lite/workspace_template \
  --job-slug example-company-backend-engineer-123 \
  --decision apply
```

Decision meanings:

- `apply`: tracker update and promotion can proceed
- `hold`: keep the job in `jobs/inbox/` and revisit later
- `skip`: do not update the tracker, but promotion to `jobs/processed/` is allowed

## Update The Tracker

Append a validated tracker row into `tracker/applications.csv`:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/update_tracker.py \
  --workspace tools/career_agent_lite/workspace_template \
  --tracker-row tools/career_agent_lite/workspace_template/outputs/example-company-backend-engineer-123/tracker_row.json \
  --require-decision
```

Duplicate rows are skipped using the combination of company, title, and source URL. When `--require-decision` is used, only `decision=apply` can update the tracker.

## Promote A Job

Move a reviewed job from `jobs/inbox/` to `jobs/processed/`:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/promote_job.py \
  --workspace tools/career_agent_lite/workspace_template \
  --job tools/career_agent_lite/workspace_template/jobs/inbox/example-job.md \
  --status processed \
  --require-decision
```

This refuses to overwrite an existing processed file. When `--require-decision` is used, promotion is allowed for `apply` and `skip`, but blocked for `hold`.

## Sync Follow-Up State

Create or update a deterministic follow-up row from `decision.json` and `tracker_row.json`:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/sync_followup.py \
  --workspace ./career_workspace \
  --job-slug example-company-backend-engineer-123 \
  --mark-applied
```

Status meanings:

- `hold`: revisit later
- `applied`: application submitted and may need follow-up
- `skipped`: intentionally not pursuing

## View Follow-Ups

Show grouped follow-up rows:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/followup_helper.py \
  --workspace ./career_workspace
```

Optional due-date filter:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/followup_helper.py \
  --workspace ./career_workspace \
  --due-before 2026-06-15
```

## What “Zero-Token Scan” Means

Zero-token scan means the job discovery step uses no LLM calls. The scanner reads `portals.yml`, calls public ATS endpoints directly, applies simple deterministic filters from `profile.yml` when available, and writes local markdown job files.

## Recommended Real-Use Flow

1. Initialize a real workspace:
```bash
./.venv/bin/python tools/career_agent_lite/scripts/init_workspace.py \
  --target ./career_workspace
```
2. Run `doctor.py` against `./career_workspace`.
3. Fill in `cv.md`, `profile.yml`, and `constraints.md`.
4. Run `scan_portals.py` against `./career_workspace`.
5. Use `workspace_status.py` to inspect progress as you work.
6. Continue with prompt preparation, validation, review, decision, tracker update, and promotion in the same workspace.

## Development And Demo Flow

For a guided non-ATS demo, see [examples/demo_flow.md](examples/demo_flow.md).

## Demo Flow

The following flow still works against `workspace_template/` for development and demo purposes:

1. Run `doctor.py` to confirm the workspace is healthy.
2. Run `scan_portals.py` to collect jobs locally.
3. Run `prepare_prompt.py` for a selected workflow and job.
4. Open the generated prompt and use it manually with Codex.
5. Save Codex output files under `outputs/<job-slug>/`, including required JSON companions.
6. Run `validate_outputs.py`.
7. Run `package_application.py` to build `application_review.md`.
8. Review `application_review.md`.
9. Run `record_decision.py` with `apply`, `hold`, or `skip`.
10. If the decision is `apply`, run `update_tracker.py --require-decision`.
11. If the decision is `apply` or `skip`, run `promote_job.py --require-decision` to move the job into `jobs/processed/`.
12. If the decision is `hold`, keep the job in `jobs/inbox/` and revisit later.
13. Run `sync_followup.py` to keep `tracker/followups.csv` in sync with the decision.
14. Use `followup_helper.py` or `workspace_status.py` to inspect follow-up state.

## What This Demonstrates Technically

- Local-first workflow design with explicit boundaries between candidate data, job inputs, prompts, generated artifacts, and tracker state.
- Agent-agnostic prompt orchestration through shared workflow docs plus thin agent-specific adapters.
- Deterministic validation for markdown headings, JSON field contracts, enum values, and tracker row structure.
- Human approval gates before tracker mutation or job promotion.
- Scripted job scanning, packaging, follow-up sync, and workspace inspection without introducing a larger application architecture.

## Limitations

- No web UI
- No direct ChatGPT, Claude, or Gemini authentication
- No automatic Codex execution
- No fully automated resume generation pipeline
- No outreach sending automation
- No database or API integration
- No advanced deduplication beyond deterministic filenames

## Next Milestones

- Add helper commands for generating starter JSON companions
- Add stronger validation for outreach structure and pipeline status transitions
- Add lightweight follow-up reminders and overdue highlighting refinements
- Add Claude Code and Gemini CLI parity workflows
