# Codex Adapter

This workspace is a local-first career workflow.

`workspace_template/` is a starter template, not the preferred long-term working directory.
For real use, copy it into a dedicated workspace such as `./career_workspace`.

## Required Order

1. Read `shared/career_engine.md` first.
2. Use `shared/workflows/` and `shared/rubrics/` as the source of truth.
3. Read candidate context files and the target job file before making recommendations.

## Rules

- Do not invent experience, impact, credentials, dates, or tools.
- Check hard blockers first using `shared/rubrics/blocker_rules.md`.
- When evaluating roles, keep reasoning tied to source files.
- When tailoring, return only changed resume sections or bullets.
- When a workflow requires both Markdown and JSON, write both.
- Markdown is for humans and JSON is for deterministic scripts.
- Include honesty or uncertainty notes in JSON when human review is needed.
- Keep user review mandatory before any output is treated as final.
- Prefer minimal, reviewable edits over full rewrites.

## Local Workflow

1. Use `scripts/prepare_prompt.py` to assemble the workflow prompt.
2. Read the generated prompt under `workspace/outputs/prompts/`.
3. Write the requested files into `workspace/outputs/<job-slug>/`.
4. Run `scripts/validate_outputs.py` before considering the work complete.
5. The user can run `scripts/package_application.py` to build a human review bundle.
6. The human should run `scripts/record_decision.py` after reviewing the bundle.
7. Do not decide apply, hold, or skip automatically. That decision is human-controlled.
8. Treat the recorded decision as the gate before tracker update or job promotion.
9. `scripts/workspace_status.py` can be used at any point to inspect current workspace state.
10. Follow-up state is deterministic and should be updated by scripts, not invented by the agent.
