# Demo Flow

This demo avoids live ATS scanning. It uses a fictional example job and a real local workspace at `./career_workspace`.

## Steps

1. Initialize a workspace:

```bash
python3 scripts/init_workspace.py \
  --target ./career_workspace
```

2. Validate the workspace:

```bash
python3 scripts/doctor.py \
  --workspace ./career_workspace
```

3. Copy the demo job into the workspace inbox:

```bash
cp examples/demo_job.md \
  ./career_workspace/jobs/inbox/demo-job.md
```

4. Prepare a pipeline prompt:

```bash
python3 scripts/prepare_prompt.py \
  --workspace ./career_workspace \
  --job ./career_workspace/jobs/inbox/demo-job.md \
  --workflow pipeline
```

5. Run Codex manually using the generated prompt under `./career_workspace/outputs/prompts/`.

Note:
- This step is manual.
- Save the requested files under `./career_workspace/outputs/demo-job/`.

6. Validate outputs:

```bash
python3 scripts/validate_outputs.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --workflow pipeline
```

7. Package the review bundle:

```bash
python3 scripts/package_application.py \
  --workspace ./career_workspace \
  --job-slug demo-job
```

8. Record the human decision:

```bash
python3 scripts/record_decision.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --decision apply
```

9. Update the tracker:

```bash
python3 scripts/update_tracker.py \
  --workspace ./career_workspace \
  --tracker-row ./career_workspace/outputs/demo-job/tracker_row.json \
  --require-decision
```

10. Sync follow-up state:

```bash
python3 scripts/sync_followup.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --mark-applied
```

11. Promote the job:

```bash
python3 scripts/promote_job.py \
  --workspace ./career_workspace \
  --job ./career_workspace/jobs/inbox/demo-job.md \
  --status processed \
  --require-decision
```

12. Check workspace status:

```bash
python3 scripts/workspace_status.py \
  --workspace ./career_workspace
```
