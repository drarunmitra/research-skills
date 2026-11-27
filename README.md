# research-skills

A collection of research-workflow skills for Claude, ChatGPT, and Gemini, focused on public-health and academic research. The suite spans the full lifecycle: data analysis, drafting and revising academic writing, peer review, citation management, reproducibility and archiving, teaching slides, and a separate track for non-academic content. Each skill is a portable Markdown brief (a SKILL.md) that you load into an assistant; some are pure reasoning and run on any chat model, while others drive local command-line tools and need an agent or CLI tier.

Guide and how-to: https://drarunmitra.github.io/research-skills/

## The research lifecycle

```
  qual-researcher ┐
                  ├─► research-writer ─► academic-writer ─► peer-reviewer ─┐
  time-series ────┘     (draft)           (humanize)         (review)       │
                            ▲                                               │
                            └─────────────── revise loop ◄─────────────────┘
  zotero-cite ........... citations throughout (acquire / verify / export .bib)
  reproducible-repo ..................... package + Zenodo DOI
  slides-creator-skill .................. present results
  academic-course-creator ............... teach it (course site + LMS kit)
  plain-instructions .................... steps a learner can actually follow
  content-research-writer ............... separate non-academic track
```

## Skills

### Analysis
- time-series: analyse and forecast time series in R with the tidyverts stack (tsibble, feasts, fable), including surveillance and outbreak detection.
- qual-researcher: qualitative analysis from transcript cleaning through coding, thematic analysis, framework mapping, and COREQ/SRQR reporting.
- epi-thinking: choose a study design, pick the right measure and denominator, sign and size biases, and appraise a study you are reading. Companion to peer-reviewer.
- district-risk-tiers: rank districts or sub-districts into High, Moderate and Low tiers with a rule fixed before results, what-if stability runs, a coverage check and an independent rebuild.

### Writing and review
- research-writer: draft, structure, and revise academic writing of any kind (thesis, manuscript, grant, report).
- academic-writer: revise and humanize academic prose, calibrate claims to evidence, verify citations, and convert citation styles.
- peer-reviewer: review a manuscript as a journal editor and peer reviewer, with reporting-guideline and statistics critique. Has a mode for policy documents.
- health-policy-brief: draft and check health policy briefs, action plans and dossiers for officials, with a text checker and a fresh-agent audit prompt.

### Citations and reproducibility
- zotero-cite: find and verify references, manage Zotero, export a .bib, and cite with @citekey.
- reproducible-repo: package code, data, and manuscript into a reproducible repository with a Zenodo DOI.
- numbers-audit: prove that every number in a manuscript or report traces to a file the pipeline wrote.
- typst-report-tikz: build a designed PDF report from Quarto with a custom Typst template and TikZ diagrams.
- report-infographic-plates: build infographic plates and per-area sheets for a Typst or Quarto report from the project's own output files, with a build that fails on layout errors, a number check on plate text and a fresh-agent audit.

### Teaching
- slides-creator-skill: build minimal Quarto Reveal.js teaching decks, with a layout checker, PDF export and a facilitator-guide template.
- ai-output-audit: test what an AI tool really produces (repeated runs, reference existence check, tally of caught and invented content) before a deck or paper makes a claim about it.
- academic-course-creator: build a whole course as a Quarto site plus its slide decks, teaching datasets, participant emails and Moodle question banks, all derived from one course manifest.
- plain-instructions: turn any instruction a learner follows into a numbered procedure with an explicit success criterion, and lint it with the bundled check.sh.

### Non-academic content
- content-research-writer: write non-academic content such as blogs, newsletters, and thought leadership.

## Compatibility

Skills fall into two classes. Pure-reasoning skills run on any LLM, including browser chat. Environment-dependent skills also reason but expect a CLI or agent tier with access to local tools.

| Skill | Class | ChatGPT | Claude | Gemini | Requires |
|---|---|---|---|---|---|
| research-writer | Pure-reasoning | Yes | Yes | Yes | none |
| academic-writer | Pure-reasoning | Yes | Yes | Yes | none |
| content-research-writer | Pure-reasoning | Yes | Yes | Yes | none |
| peer-reviewer | Pure-reasoning | Yes | Yes | Yes | none |
| epi-thinking | Pure-reasoning | Yes | Yes | Yes | none |
| qual-researcher | Pure-reasoning | Yes | Yes | Yes | none |
| time-series | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | R with tidyverts (tsibble, feasts, fable) |
| reproducible-repo | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | git, Quarto, R |
| zotero-cite | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | shell, Zotero with Better BibTeX on local API port 23119 |
| slides-creator-skill | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | Quarto, git, Node, decktape, Chrome |
| ai-output-audit | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | Python 3, shell, internet |
| academic-course-creator | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | Quarto, git; R only when the course teaches R |
| plain-instructions | Environment-dependent | Yes (CLI/agent) | Yes (CLI/agent) | Yes (CLI/agent) | bash (for check.sh) |

## Install

Each skill lives in its own folder with a SKILL.md. Load a skill by making that brief available to your assistant.

- Claude Code: clone or symlink each skill folder into `~/.claude/skills/`. The skill is then available by name.
- claude.ai Project: paste a skill's SKILL.md body into the Project instructions.
- ChatGPT: paste a skill's SKILL.md body into a Custom GPT or a Project. Tooled (environment-dependent) skills need Codex or agent mode to run their local tools.
- Gemini: create a Gem from the SKILL.md body, or use the Gemini CLI. Tooled skills need the CLI.

## License

Content is licensed CC BY 4.0. See LICENSE.
