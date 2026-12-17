---
name: docs-conflict-check
version: 0.1.0
allowed-tools: Read, Grep, Glob, Bash
description: >
  Use when a research project has many working documents (plans, review rounds,
  verification logs, handoffs) and you need to know where they contradict each
  other, e.g. "do my docs disagree anywhere", "check this project for conflicts",
  "is anything stale", "which number is the current one", "what is still open".
  Read-only. Reports clashes with file, line and quote. Does not edit documents
  and does not check numbers against the pipeline (use numbers-audit for that).
---

# Checking a project's documents for conflicts

Long projects drift. A register says "item 13: no work" while the log says "partly
checked". A plan says "use v3" while the pipeline runs v2. A review says "only 10%"
and a later amendment says 23.5%. Each file looks fine alone. This skill finds the
clashes across files.

Pilot evidence (Nov 2026, two projects): agents reading the raw files answered 10 of
10 control questions and caught conflicts that a keyword script missed. A machine-made
index did not change accuracy. So this skill reads the real files.

## When to run it

Run it at each project milestone (a draft finished, a plan version issued, before submission). Also run it right after any decision that changes a fact stated in several files (a count, a label, a design choice, a dropped analysis), because old copies of the plan and notes keep the old fact. Add it to the project's own rule file so it is not forgotten.

## Rules

1. **Read-only.** Never edit a project document. Report only.
2. **Allowlist.** Read only `intent.md`, `progress.md`, `docs/**/*.md`, `manuscripts/**/*.md`
   and `.qmd` text. Skip `docs/hub/`, `docs/_generated/`, `data-raw/`, `data/`, interviews,
   transcripts, and anything with patient or personal data.
3. **NO_LLM.** If the project folder has a file named `NO_LLM`, stop and say so.
4. **Quote, do not paraphrase.** Every finding gives `file:line` and the exact phrase for
   both sides of the clash.
5. **Say which side is newer** (file edit date, or the date written in the text). Do not
   decide which side is right. Mark that as the owner's call.
6. **Never write a generated summary into the project as a source.**

## Steps

1. Run the pre-check: `python <skill_dir>/scripts/docs_conflicts.py <project_dir> [--log <file>]`.
   It finds status clashes against a verification log, name-version clashes (CHIRPS v2 vs
   v3) and docs edited before the log. It is fast and cheap. It misses most real clashes.
2. List the files (Glob) and their edit dates. Read the newest status files first:
   registers, logs, handoffs, progress notes, then plans and review rounds.
3. Check these five kinds of clash. Use Grep for the key terms, then Read the lines:
   - **Status:** one file says an item is open, done, or not started; another says otherwise.
   - **Number:** the same quantity (a count, a share, a date) has different values in files.
     Also a number used in one place (155) and a headline elsewhere (156) with no file
     reconciling them.
   - **Version/method:** a rule says use X; the pipeline or another file uses Y.
   - **Superseded claim:** an old headline that a later review or amendment replaced.
     Check whether the old headline still appears in the newest draft or summary.
   - **Stale doc:** a doc states statuses or numbers but was last edited before the file
     that holds the truth.
4. Report (in chat) as a table: kind, side A (`file:line`, quote), side B (`file:line`,
   quote), newer side, what the owner must decide. Rank by effect on a deliverable.
5. End with: files read, files skipped, and what you could not check (for example `.qmd`
   draft not read, or no verification log found).
6. Only if the user asks, save the table to `<project>/docs/_generated/CONFLICTS.md` with
   a first line "Machine-written. Not a source."

## Limits

- Finds disagreement, not truth. Two files can agree and both be wrong.
- Does not trace numbers to analysis outputs: use `numbers-audit`.
- Cost grows with project size: about 90K tokens and 20 tool calls for 44 docs (690 KB).
