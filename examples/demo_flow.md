# Demo Flow

This demo avoids live ATS scanning. It uses a fictional example job and a real local workspace at `./career_workspace`.

## Steps

1. Initialize a workspace:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/init_workspace.py \
  --target ./career_workspace
```

2. Validate the workspace:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/doctor.py \
  --workspace ./career_workspace
```

3. Copy the demo job into the workspace inbox:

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

5. Run Codex manually using the generated prompt under `./career_workspace/outputs/prompts/`.

Note:
- This step is manual.
- Save the requested files under `./career_workspace/outputs/demo-job/`.

6. Validate outputs:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/validate_outputs.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --workflow pipeline
```

7. Package the review bundle:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/package_application.py \
  --workspace ./career_workspace \
  --job-slug demo-job
```

8. Record the human decision:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/record_decision.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --decision apply
```

9. Update the tracker:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/update_tracker.py \
  --workspace ./career_workspace \
  --tracker-row ./career_workspace/outputs/demo-job/tracker_row.json \
  --require-decision
```

10. Sync follow-up state:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/sync_followup.py \
  --workspace ./career_workspace \
  --job-slug demo-job \
  --mark-applied
```

11. Promote the job:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/promote_job.py \
  --workspace ./career_workspace \
  --job ./career_workspace/jobs/inbox/demo-job.md \
  --status processed \
  --require-decision
```

12. Check workspace status:

```bash
./.venv/bin/python tools/career_agent_lite/scripts/workspace_status.py \
  --workspace ./career_workspace
```
