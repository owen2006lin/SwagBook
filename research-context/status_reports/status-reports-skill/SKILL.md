---
name: status-reports
description: Create, read, edit, or synthesize weekly and milestone status reports in research-context/status_reports. Use when asked to write a weekly recap, run a quick pulse or milestone probe, update an existing report, or review project progress, results, discovery, novelty, and story across reports.
---

# Status reports

Weekly status reports live in `research-context/status_reports/`. They probe the state of the project at the end of each week across four pillars: **Results**, **Discovery**, **Novelty Check**, and **Story**.

Everything below is relative to `research-context/status_reports/`. `README.md`, `*-template.md`, `example-weekly-recap.md`, and `status-reports-skill/` are reference/template files, not active project reports.

## Templates and naming

Pick the template that matches the request:

- **`weekly-recap-template.md`** — Default full end-of-week status report.
- **`quick-pulse-template.md`** — Compact 1-page check-in for lighter weeks (setup, long runs, reading).
- **`milestone-probe-template.md`** — Deeper monthly or phase-gate review synthesizing multiple weeks.

Naming conventions:

- **Weekly / quick pulse reports:** match whatever convention existing reports in this folder already use (`YYYY-Www.md`, e.g. `2026-W01.md`, or `week-NN.md`, e.g. `week-01.md`). If no reports exist yet, default to `YYYY-Www.md` unless the user specifies otherwise.
- **Milestone probes:** `milestone-YYYY-MM.md` or `milestone-<slug>.md`.

Never overwrite `*-template.md` files when creating a report. Only edit templates if the user explicitly asks to change the template structure.

## Reading and reviewing reports

- List existing reports in `research-context/status_reports/` (ignoring templates, `README.md`, `example-weekly-recap.md`, and `status-reports-skill/`) to see chronological history.
- Before creating a new weekly report, read the most recent report (if one exists) to check:
  - last week's **Top Priorities** (what actually finished vs. slipped),
  - last week's **Single weakest link** and **Novelty verdict**,
  - any **Open Questions & Decisions Needed** that should be followed up on.
- When asked for a trend summary or synthesis (e.g. "how has the story changed?" or "what keeps blocking us?"), read the frontmatter (`status`, `confidence`, `phase`) and relevant sections across reports and cite specific report filenames.

## Creating a new report

1. Check existing reports for naming consistency and read the latest report for continuity.
2. Choose the appropriate template (`weekly-recap-template.md` by default).
3. If the user hasn't provided enough detail for one or more of the four pillars (**Results**, **Discovery**, **Novelty Check**, **Story**), probe them with short, targeted questions before finalizing — or, if they want a draft immediately, fill in what is known and explicitly mark missing items as `TBD` / `Needs check`.
4. **Never fabricate** metrics, experiment outcomes, citations, or prior-work claims. If no literature was checked that week, record that honestly (e.g., `None — lit check needed`) rather than inventing references.
5. Fill out the YAML frontmatter accurately (`week`, `date`, `phase`, `status`, `confidence`).
6. Remove the HTML guidance comments (`<!-- ... -->`) from the new report so it stays clean and scannable.
7. Keep the report concise enough to read in 2–3 minutes.

## Editing an existing report

- Preserve honest negative results, failed experiments, and unresolved novelty risks — do not soften or hide setbacks when polishing prose.
- When new outcomes or decisions change the overall state, update both the relevant section(s) and the YAML frontmatter (`status`, `confidence`, `phase`, or `decision`) and **Snapshot / TL;DR** so the top of the file stays consistent with the body.
- When correcting numbers or citations, keep metric tables aligned (Outcome, Verdict, Links / Artifacts).

## Running a milestone probe

When asked for a monthly or phase-gate review:

1. Read all weekly reports from the target period.
2. Start from `milestone-probe-template.md`.
3. Roll up headline findings, closed dead ends, conceptual shifts, prior-work overlap risks, and narrative gaps directly from the weekly reports — flagging any recurring blockers or unaddressed novelty risks.
4. End with a clear recommendation (`continue`, `narrow-scope`, `pivot`, or `pause`) and concrete exit/pivot criteria for the next phase.

## Quality checks

Before finishing any create or edit operation, verify:

- Frontmatter values match the allowed options and agree with the body.
- All four pillars (**Results**, **Discovery**, **Novelty Check**, **Story**) are present and candid.
- No leftover template HTML comments remain in the final report.
- Template files (`*-template.md`) were not accidentally modified.
