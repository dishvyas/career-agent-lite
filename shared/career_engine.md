# Career Engine

Career Agent Lite is a local-first workflow for evaluating jobs, tailoring materials, and tracking applications without depending on a hosted product.

## Core Principles

- Candidate files are the source of truth.
- Never invent experience, impact, titles, dates, or tools.
- Human review is mandatory before any tailored material is used externally.
- Check blockers early so effort is not wasted on poor-fit or ineligible roles.
- Prefer deterministic retrieval and structure before free-form drafting.

## Operating Order

1. Read candidate context files in the workspace.
2. Read the target job file from `jobs/inbox/` or `jobs/processed/`.
3. Apply blocker rules before deeper analysis.
4. Use the shared workflow document that matches the task.
5. Use the shared rubrics when scoring or recommending action.
6. Return outputs in a concise, reviewable format.

## Required Inputs

- `cv.md`
- `profile.yml`
- `positioning.md`
- `constraints.md`
- `resume_rules.md`
- target job file

## Output Expectations

- Be explicit about uncertainty.
- Separate hard blockers from softer fit concerns.
- Preserve traceability to source materials.
- Keep edits minimal when tailoring.
