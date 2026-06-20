# Career Agent Lite — Project Story

## What this is

Career Agent Lite is a local-first, agent-agnostic career workflow tool designed to work with Codex, Claude, Gemini-style coding agents, and similar CLI-driven assistants without requiring API keys. It provides the workspace structure, prompts, rubrics, deterministic scripts, validation layers, and human approval gates needed to turn agent output into a practical, reviewable workflow.

## Why I built it

The goal was to build a practical job-search workflow inspired by Career-Ops, but much smaller, easier to demo, and more suitable as a learning and resume project. The point was not to build a complex platform. The point was to understand what parts of an AI-assisted workflow should remain deterministic, what parts benefit from agent reasoning, and how to keep the whole system understandable and safe to use locally.

## Core architecture

Career Agent Lite is intentionally split into a few clear layers:

- Deterministic Python scripts for setup, scanning, prompt generation, validation, packaging, decisions, tracker updates, follow-up sync, and job promotion.
- Agent-generated reasoning and writing for fit analysis, resume tailoring, and outreach drafting.
- Shared workflow and rubric docs that act as the source of truth across agents.
- Workspace files that hold candidate context, job inputs, outputs, and tracker state.
- Markdown and JSON output contracts so human-readable output and machine-checkable output stay aligned.
- A human decision gate so the workflow does not continue without explicit approval.

Simple flow:

```text
init workspace
→ doctor
→ scan portals
→ prepare prompt
→ Codex/agent outputs
→ validate outputs
→ package review
→ record decision
→ update tracker
→ sync follow-up
→ promote job
→ workspace status
```

## What the dry run proved

The first dry run produced output that was useful to a human reader but failed strict validation. Codex generated reasonable content, but the files did not consistently match the required markdown headings, JSON field names, enum values, and type expectations.

The prompt and output contracts were then hardened. After that change, the second dry run passed strict validation for:

- `fit_report.md`
- `fit_report.json`
- `resume_changes.md`
- `resume_changes.json`
- `outreach.md`
- `tracker_row.json`

The main lesson was simple: the hard part is not getting an LLM to produce something useful; the hard part is getting it to produce something useful and machine-validatable.

## Human-in-the-loop design

Career Agent Lite is intentionally not an auto-apply system. It does not send messages, does not apply to jobs, and does not update tracker state or promote jobs unless validated outputs exist and a human decision has been recorded. Review packaging and decision gating are first-class parts of the workflow, not afterthoughts.

## Why this is technically meaningful

- Local-first workflow design keeps the system simple, inspectable, and privacy-aware.
- An agent-agnostic adapter pattern separates shared workflow logic from Codex, Claude, or Gemini-specific instructions.
- Deterministic validation around LLM output makes the workflow safer and easier to automate.
- Structured context engineering improves consistency without requiring app-level orchestration.
- Zero-token ATS scanning shows where traditional scripts are better than LLM calls.
- A human approval gate makes downstream state changes explicit and auditable.
- Follow-up state sync keeps decisions, tracker rows, and next actions aligned.
- The project reflects practical CLI and product thinking rather than only prompt experimentation.

## Current limitations

- Codex, Claude, and Gemini still run manually.
- There is no PDF rendering yet.
- There is no dashboard.
- There is no Gmail or calendar integration.
- There is no auto-apply path.
- Scanner support is limited to the supported ATS endpoints.
- Output quality still depends heavily on workspace context quality.

## Resume / interview framing

Built a local-first, agent-agnostic career workflow assistant that uses Codex/Claude/Gemini-style agents for job-fit reasoning and resume tailoring while deterministic Python scripts handle scanning, prompt preparation, output validation, review packaging, decision gates, tracker updates, follow-up state, and job promotion. The system enforces markdown + JSON output contracts and keeps the workflow human-in-the-loop without requiring API keys.

Possible resume bullets:

- Built a local-first career workflow tool that combines agent-generated reasoning with deterministic Python validation, packaging, decision gating, and tracker automation.
- Designed markdown + JSON output contracts for AI-generated artifacts and hardened prompt instructions until strict validation passed in a real dry run.
- Implemented a small agent-agnostic CLI workflow spanning ATS scanning, prompt preparation, review packaging, follow-up state sync, and human-approved job progression.

## Next milestones

- Completed: dry-run packaging, decision recording, tracker updates, follow-up sync, and job promotion are now implemented in the scripted workflow.
- Completed: a guided demo runbook exists at `../examples/demo_flow.md`.
- Future work: add helper commands for starter JSON companion files when users want to bootstrap outputs manually.
- Future work: tighten validation around outreach quality and pipeline status transitions.
- Future work: add lightweight export options such as PDF-friendly review packaging without changing the local-first architecture.
