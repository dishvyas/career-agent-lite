# Tailor Workflow

Use this workflow to produce minimal, truthful tailoring suggestions.

1. Confirm there are no hard blockers that make tailoring wasteful.
2. Read the job posting, CV, positioning, story bank, and resume rules.
3. Suggest only changes supported by source material.
4. Return only the resume sections or bullets that should change.

Required output files:
- `resume_changes.md`
- `resume_changes.json`

Required markdown headings for `resume_changes.md`:
- `# Resume Changes`
- `## Summary Changes`
- `## Bullet Changes`

Required JSON fields for `resume_changes.json`:
- `role_target` as a non-empty string
- `company` as a non-empty string
- `review_required` as a boolean

Optional JSON fields:
- `source_job_file` as a string
- `positioning_angle` as a string
- `changed_sections` as an array of strings
- `removed_or_deemphasized_sections` as an array of strings
- `keywords_added` as an array of strings
- `honesty_notes` as an array of strings

Contract rules:
- Do not rename headings or JSON fields.
- Use empty arrays or empty strings when data is unavailable.
- Include honesty or uncertainty notes when human review is needed.
