# Pipeline Workflow

Use this workflow to produce a small, reviewable application packet for one job.

1. Evaluate the role against the candidate context first.
2. If blockers are severe, say so clearly before tailoring or outreach.
3. Suggest only truthful resume changes supported by source material.
4. Draft concise outreach only if the role is worth pursuing.
5. Produce a tracker row with factual application state only.

Required output files:
- `fit_report.md`
- `fit_report.json`
- `resume_changes.md`
- `resume_changes.json`
- `outreach.md`
- `tracker_row.json`

Required markdown headings:

For `fit_report.md`:
- `# Fit Report`
- `## Score`
- `## Blockers`
- `## Recommendation`

For `resume_changes.md`:
- `# Resume Changes`
- `## Summary Changes`
- `## Bullet Changes`

For `outreach.md`:
- `# Outreach`
- `## Draft`
- `## Review Checklist`

Required JSON field contracts:

For `fit_report.json`:
- `company`
- `title`
- `score` as an integer from 0 to 10
- `blockers` as an array of strings, use `[]` when there are none
- `recommendation` as one of `pursue`, `pursue_with_caution`, `skip`

Optional `fit_report.json` fields:
- `strengths` as an array of strings
- `gaps` as an array of strings

For `resume_changes.json`:
- `role_target`
- `company`
- `review_required` as a boolean

Optional `resume_changes.json` fields:
- `source_job_file`
- `positioning_angle`
- `changed_sections`
- `removed_or_deemphasized_sections`
- `keywords_added`
- `honesty_notes`

For `tracker_row.json`:
- `company`
- `title`
- `status`
- `source_url`

Optional `tracker_row.json` fields:
- `notes`
- `next_action`

Contract rules:
- Do not rename headings or JSON fields.
- Use empty arrays or empty strings when data is unavailable.
- `score` must be an integer.
- Do not invent experience, blockers, or links.
