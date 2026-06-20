# Evaluate Workflow

Use this workflow to score a specific role against the candidate profile.

1. Read the job posting and candidate context.
2. Check hard blockers first.
3. Apply the scoring rubric.
4. Explain match strengths, likely gaps, and recommended disposition.

Required output files:
- `fit_report.md`
- `fit_report.json`

Required markdown headings for `fit_report.md`:
- `# Fit Report`
- `## Score`
- `## Blockers`
- `## Recommendation`

Required JSON fields for `fit_report.json`:
- `company` as a non-empty string
- `title` as a non-empty string
- `score` as an integer from 0 to 10
- `blockers` as an array of strings, use `[]` when there are none
- `recommendation` as one of `pursue`, `pursue_with_caution`, or `skip`

Optional JSON fields:
- `strengths` as an array of strings
- `gaps` as an array of strings

Contract rules:
- Do not rename headings or JSON fields.
- Use empty arrays when data is unavailable.
- Keep the recommendation enum exactly as listed.
