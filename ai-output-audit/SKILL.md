---
name: ai-output-audit
version: 1.0.0
description: |
  Tests what an AI tool really produces before a talk, paper or course says
  something about it. Runs the same prompt several times, saves every raw
  output, checks that cited references exist (PubMed and Crossref), tallies
  which planted problems each AI review caught, records invented or assumed
  content, and reports honestly, including "none found". Also gives the brief
  for subagents that verify sources for slides. Use when a deck, handout or
  manuscript shows AI-written text, AI-written references or an AI peer review,
  or claims that AI "invents references" or "catches errors".
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch, WebSearch
---

# ai-output-audit

A demo built on one AI run is an anecdote. This skill turns it into a small, honest test and keeps the claims on the slide inside what the test showed.

## When to use

- A deck or handout shows an AI-written introduction, reference list or peer review.
- Someone wants to say what AI is good or bad at, and needs evidence from this task.
- Subagents will verify the sources behind a teaching deck.

## Pairs with

- slides-creator-skill: the audited results go on slides, and its layout check covers the slides.
- zotero-cite: verified references go into Zotero. This skill only tests that they exist.
- academic-writer: citation integrity and claim calibration in the text itself.
- numbers-audit: when the audited numbers come from an analysis pipeline.

## The protocol

1. Fix the prompt and the input. Write the exact prompt, and the exact excerpt if a document is pasted after it. Do not tune the prompt after seeing output. Keep it naive unless the point is to compare prompts.
2. Run it several times. Eight or nine fresh calls is enough for a teaching claim: for example five on a small model and three on a larger one. Use fresh subagents, each told to use no tools and reply with only the output. Say in the write-up that the instruction (for example "answer from memory") can change the output; later runs added "verify these" notes that a normal chat would not.
3. Save every output raw and unedited, one file per run, with the model, date and prompt at the top. Never fix typos. If a subagent returns no text, ask it once to resend; do not rewrite it.
4. Check references by machine, then by reading.
   - Collect the distinct references into a CSV and run `scripts/check_refs.py`. It finds a record in PubMed by journal, volume and first page, confirms the title, and records a Crossref DOI only when the journal also matches.
   - A reference with no match needs a manual search before it is called fabricated. The citation may be garbled.
   - Existence is not support. Judge whether the paper says what the sentence says by reading the abstract (better, the full text), and say which you read. Report the two numbers separately: references that exist, and references that support their sentence.
   - Grey literature (a report) cannot be checked this way. Search for it, and say it was not opened if it was not.
5. For AI reviews or critiques, list the planted problems before running anything, then tally per run which ones were caught. Search each file with a pattern per problem, then read to confirm: a keyword count can miss a paraphrase and can count a mention that asks for nothing. Count a passing remark but label it.
6. Look for invented or assumed content: a problem that is not in the text (search the source for it), a detail the source never states, a request that an excerpt cannot satisfy, a reference that does not exist, praise that does not match the verdict. Record each with the run and quote.
7. Write the tally in a file next to the outputs (planted problems, unplanted but real problems, invented content, verdicts, limits). Put the counts on the slide as "n of N runs".

## Reporting rules

- Report what was observed, with N. Say "no fabricated journal paper was found in 45 references", not "AI is reliable" and not "AI always invents references".
- Known risks that did not occur in the runs (sycophancy, invented references) may be named as known risks, labelled as not observed here.
- Say what the demo cannot show: other models, other prompts and other days will differ, and published rates come from older models with their own definitions.
- A plant for teaching (for example a fake reference added to the real list) is labelled as a plant on the slide, in the notes and in the README. Check the plant against PubMed and say so.
- A model answer written by the assistant that planted the problems is not a human review. Label the column "model answer", say it catches everything by design, and tell the presenter to replace it with their own.
- Compare published numbers carefully. Two subagent reports once swapped the GPT-4 versus human overlap with the human versus human overlap. When two reports give different numbers for the same study, open the source.

## Brief for source-verification subagents

Give each subagent a narrow list of claims and these rules:

- Fetch each source yourself. Never answer from memory.
- For every item report: full citation with URL, DOI or PMID; whether you opened it (full text, abstract only, could not open); the key finding with numbers as stated; an exact quote of at most 15 words; a verdict (verified, abstract only, secondary only, not found).
- If a site blocks you, say so. Try PMC, Europe PMC, arXiv, an archived copy or a PDF mirror, and label the copy. Do not guess.
- Correct the brief: report any title, number or year in the brief that the source contradicts.
- Write the result to a file in the project (for example `docs/lit_A_topic.md`) and nothing else.

Afterwards, read the files yourself, cross-check numbers that appear in two reports, and keep every unverified item out of the slides or label it as unverified in the notes.

## Platform compatibility

- Class: environment-dependent (needs a shell, Python 3 and internet access for the reference check, and the ability to start fresh subagent calls).
- Requires: Python 3 standard library only. Run scripts with `python -I`.
- The protocol and reporting rules work on any assistant that can run a prompt several times in fresh sessions.
