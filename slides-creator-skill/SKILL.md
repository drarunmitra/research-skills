---
name: slides-creator-skill
version: 1.2.0
description: |
  Builds and publishes teaching slide decks as Quarto
  Reveal.js presentations in a minimal house style: stock Quarto defaults plus a
  tiny style.css: NEVER imported display fonts, colour-variable palettes,
  custom themes, gradient boxes, or bordered headings. Structure comes from
  native Quarto constructs (callouts, columns, panel-tabset, .smaller,
  fragments, .important). Use when asked to create, draft, restyle, or
  de-fancify a lecture/seminar/CME slide deck, or to render and publish one
  to GitHub Pages.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Bash
---

# Slides Creator (house style)

Create teaching decks with a minimal, durable house style: **stock Quarto
Reveal.js with at most a tiny `style.css`.** The pedagogy and visual interest
come from *native Quarto features*, not bespoke CSS.

This rule was learned the hard way: a deck authored with imported serif display
fonts (Spectral/Playfair), a `:root` colour palette, `theme: simple`,
gold-underlined headings, and gradient `.ask`/`.park` boxes was rejected as too
"fancy." The fix was to delete all of it and lean on native constructs.

## When to use

- "Make slides / a deck / a presentation for <topic>"
- "Create a Quarto Reveal.js lecture / seminar / CME"
- "This deck looks too fancy, match my usual style"
- "Render and publish these slides to GitHub Pages"

## Pairs with

This skill presents work the rest of the suite produced:
- **time-series**, **qual-researcher**, and **research-writer** -- accept their figures and results to put on slides.
- **zotero-cite** -- supply `@citekey`s and a `.bib` for the references slide.
- **reproducible-repo** -- reuse pre-rendered figures from the compendium rather than regenerating them.

## The house style: non-negotiable

**DO**
- Start from stock Quarto `revealjs` (the default theme; do not set `theme:`).
- Keep the front matter minimal (see template below).
- Use a **tiny `style.css`**: logo placement + `.important` (accent colour) +
  `.inverse` headings (white). That's the whole sheet. Copy
  `assets/style.css` from this skill verbatim.
- Build structure with **native Quarto**:
  - `::: {.callout-note}` / `.callout-tip` / `.callout-important` /
    `.callout-warning`: for answers, asides, key points, "ask the class"
    prompts (use `appearance="simple"` for an understated look).
  - `:::: {.columns}` + `::: {.column width="50%"}` for two-up layouts.
  - `::: {.panel-tabset}` with `###` tabs for compare/contrast.
  - `{.smaller}` on the slide heading for dense slides (it is built in).
  - `. . .` to reveal content incrementally; `{.fragment}` on elements.
  - `[text]{.important}` for inline accent emphasis, or `::: {.important}`
    to colour a whole label/line.
- Dark divider/section slides: `# Section title {.inverse background-color="#222222"}`
  (pick a divider colour to taste; the `.inverse` rule turns headings/text white
  so they stay readable).
- Diagrams: pick by how much text the boxes carry.
  - Boxes with 1-3 word labels (flow, pyramid, cycle, 2×2, Venn):
    `quarto-diagrams` extension, see `references/advanced-and-extensions.md` §C4.
  - Boxes that must hold a sentence each: a native table (`↓` in the first
    column for a flow) or `:::: {.columns}`.
  - Branching flowcharts / sequence diagrams: ```` ```{mermaid} ````. A wide
    `flowchart LR` with four multi-line nodes rendered tiny and clipped its
    text on a 1280×720 slide, even with `%%| fig-width: 11`. Keep nodes to one
    short line.
  - Render and screenshot every diagram slide before keeping it.
- Keep `embed-resources: true` so the `.html` is a
  single portable file (good for sharing and GitHub Pages).

**DON'T**
- No `@import url(...fonts...)` / Google Fonts / display typefaces.
- No `:root { --custom: ... }` colour-variable palettes.
- No `theme: simple` (or any non-default theme) unless explicitly asked.
- No gradient/border "boxes"; use native callouts instead.
- No bordered/underlined headings, custom `transition:`, etc.
- Don't invent bespoke classes (`.ask`, `.park`, `.stat-box`, …). If you
  catch yourself writing a new CSS class, replace it with a native callout
  or `.important`.

> Reference: this mirrors a deck with a tiny style.css, a zero-CSS deck, and a
> deck on the stock default theme.

## Standard front matter

```yaml
---
title: "<Deck title>"
subtitle: "<optional one-line subtitle>"
author: "<Your name>"
institute: "<Your institution>"
date: today
format:
  revealjs:
    slide-number: true
    # logo: logo.png   # optional - add your own logo and uncomment
    css: style.css
    embed-resources: true
---
```

If you want a logo, drop a `logo.png` into the deck folder and uncomment the
`logo:` line. Copy `assets/style.css` next to the `.qmd`.

## Workflow

1. **Scaffold** the deck folder: `<topic>/index.qmd` (or
   `<topic>_slides.qmd`), `style.css`, an optional `logo.png`, and an
   `images/` subfolder for figures.
2. **Draft** content from the standard front matter + `assets/template.qmd` as
   a starting skeleton. One idea per slide; lean on callouts/columns/tabsets.
3. **Figures**: prefer pre-rendered PNGs in `images/`, or generate them in R
   following good conventions: native pipe `|>`, `here::here()` paths,
   `snake_case`, `pak::pak()` installs, tidyverse + ggplot2, and **seed all
   stochastic data** (`set.seed(...)`) for reproducibility.
4. **Render**: `quarto render <file>.qmd` (produces a self-contained `.html`).
   No R is needed if the deck only uses mermaid + pre-made images.
5. **Review** against the DO/DON'T list, then grep the rendered `.html` to confirm
   no font imports leaked in: `grep -c "Playfair\|Spectral\|@import" file.html`.
6. **Layout check** every slide: run `assets/overflow_check.js` (see "Layout
   check" below), fix each flagged slide, and look at the screenshots.
7. **Export a PDF** for the presenter (decktape, or headless Chrome print).
8. **Facilitator guide**, when someone else will present the deck: see
   "Facilitator guide" below.

## Publishing to GitHub Pages (optional)

When asked to publish (use an example deploy as the worked example):
- The repo holds **HTML only**: `index.html` (the deck) + any extra pages +
  a `.nojekyll` file. Source qmd/css/images stay out of the Pages repo.
- If `gh` is not authenticated, push with **git over HTTPS**; your git
  credential helper supplies the token.
- Stage in a temp dir **outside any synced folder (Dropbox/OneDrive/etc.)** so
  no `.git` syncs into the teaching folder (e.g. `$(mktemp -d)` on macOS/Linux
  or `%TEMP%` on Windows).
- Rename the main deck's HTML to `index.html` in the staging dir.
- Enable Pages via the REST API only with the user's go-ahead (it requires
  reading their stored token via `git credential fill`); otherwise have them
  flip Settings → Pages → source `main` / root.
- Update flow: re-render → copy HTML to `index.html` in the stage →
  `git add/commit/push origin main` → Pages auto-rebuilds.

Source repo variant (the repo also holds the qmd, handout, PDFs and notes):
- Pages can serve the repo root, because the rendered deck is `index.html` at
  the top level. Add an empty `.nojekyll` file so Jekyll leaves the files alone.
- Pages on a private repo needs a paid GitHub plan. Ask the user whether the
  repo may be public before changing visibility, and say what becomes visible
  (source, raw AI outputs, notes). Then:
  `gh repo edit OWNER/REPO --visibility public --accept-visibility-change-consequences`
  and `gh api -X POST repos/OWNER/REPO/pages -f "source[branch]=main" -f "source[path]=/"`.
- The first build reports `errored` or 404 for a minute. Check
  `gh api repos/OWNER/REPO/pages/builds/latest --jq .status` until it says
  `built`, then request the page and any facilitator guide to confirm a 200.
- Report the live URLs, and say that the whole repo is now public.

## Lessons from real decks (check before you render)

- **Credit lines:** never start a line with `@key.` (key plus a period). Pandoc reads it as an example-list marker, so the source vanishes from the References slide. Start with "Source: @key." or put a comma after the key.
- **Long cite lists** in a `::: credit` expand to full author-year text and overlap the footer. Keep credits to one or two sources. Put long lists in the speaker notes.
- **Figure after a bullet list** can render blank (stretch height collapses). Put the figure first, then one line of text under it.
- **Plain backgrounds:** no navy or coloured section dividers and no coloured Take Home slide, unless the user asks. A divider slide with only a title is dead space; drop it.
- **Wording:** plain, descriptive, neutral. No casual or gimmicky phrases in titles, bullets or case names (use "a 58-year-old woman with diabetes", not a named character).
- **Series decks:** open with a short bridge slide from the previous lecture (what it ended on, how today follows, what comes next). Then the objectives.
- No acknowledgement or "slides prepared with" slide unless the user asks for one. Two presenters' decks had it removed on request. A footer with the session name is enough.
- **Visual check:** `quarto render` passing is not enough. These steps use local tools (Chrome, pdftoppm from poppler, montage from ImageMagick); if one is missing, use another way to view every slide as an image. Print with headless Chrome (`chrome.exe --headless --no-pdf-header-footer --virtual-time-budget=30000 --print-to-pdf=out.pdf "file:///.../deck.html?print-pdf"`), run `pdftoppm -r 40 -png`, then `montage s-*.png -tile 7x all.png` and look at every slide. Overflow, blank figures and footer overlaps only show here.
- Asides collide with tables: a long table plus an `.aside` can overlap near the footer. Add `{.smaller}` to the slide heading, shorten the table, or move the aside text to the notes.
- Tabsets that hold long lists overflow in one tab while the other looks fine. Put list items in two `columns` inside the tab, and check every tab (the layout checker does).
- Mixed quotes break in italics: a reply quoted with double quotes that contains double quotes renders as `changed"causes"`. Use single quotes inside.
- Speaker-note clocks: every slide notes line starts `Clock: a–b (cumulative n min)`. When you add or remove a slide, renumber every later line and check the total.
- **Re-render fails with "permission denied"** on the HTML: a viewer still holds the file. Wait a few seconds and run it again.
- **Drawn stand-in figures:** if an official figure cannot be saved, draw a simple diagram with matplotlib, label it "simplified teaching diagram" with its sources, and say so in the notes.

## Layout check

`quarto render` passing says nothing about overflow. Run:

```bash
npm i -g decktape
export DECKTAPE_NM="$(npm root -g)/decktape/node_modules"
node assets/overflow_check.js deck.html shots/
```

The script opens every fragment, clicks every tab of every `panel-tabset`, measures the lowest visible element at 1280x720, and flags a slide when content reaches the footer zone or leaves the viewport. It saves one PNG per slide and tab, and exits 1 if anything is flagged. Fix each flag, run it again until it reports zero, then build a montage (`montage shots/s-*.png -tile 3x -geometry 640x360+4+4 all.png`) and look at it: the script cannot see an aside that overlaps a table. Heading-only divider slides are ignored.

For the PDF export use `decktape reveal --chrome-path "<chrome>" --size 1280x720 deck.html deck.pdf`. Tabs print as separate pages and speaker notes are not included. Headless Chrome `--print-to-pdf` needs a full path for the output file, not a relative one.

## Facilitator guide

When a different person presents the deck, ship a facilitator guide next to it: `facilitator_guide.html` plus a PDF. Start from `assets/facilitator_guide_template.html` (a single file, no external fonts, dark mode, print styles). Sections:

1. What people should leave with, and what is synthetic.
2. Before the session: the day before and in the room, as tick boxes. Put any "do this first" item in a warning box (for example a model answer the presenter must replace with their own).
3. Run of show: a table of clock minutes, slide numbers and what to do. Take the clock lines from the speaker notes, and check the minutes add up to the session length.
4. One section per activity: set-up, an answer key table (problem, where in the text, what a good answer says), genuine problems that were not planted, and a debrief script.
5. Running late (an ordered cut list with minutes saved, and what never to cut) and running early.
6. Questions you may get, in collapsible blocks.
7. A table of neighbouring sessions: what each owns and what this session does about it.
8. Check before you teach: what was not verified, what is synthetic, and the file list.

Export the PDF from a copy of the HTML with every `<details>` set to `open`, or the answers print hidden.

## Recipes & deeper reference

When a slide needs more than the basics, consult these cookbooks (all examples
are teaching-oriented and, unless flagged, pure-native = on-brand):

- `references/revealjs-cookbook.md`: native features by use case: step reveals
  & fragments, building a figure in layers with `.r-stack` (e.g. the Snow spot
  map), columns, fit/stretch/absolute layout, overflow, backgrounds, speaker
  notes, vertical navigation, transitions, and built-in plugins (chalkboard,
  menu). **Start here.**
- `references/figures-and-code.md`: sizing R/ggplot plots for legibility
  (`fig-width`/`fig-asp`/`auto-stretch`), progressive code reveals
  (`code-line-numbers`), and output placement (`output-location:
  fragment/slide/column`). For analytic slides (attack-rate tables, RR, curves).
- `references/advanced-and-extensions.md`: auto-animate (morph state→state),
  fragment-triggered JavaScript, and opt-in extensions (quarto-timeline,
  quarto-revealjs-animate for SVG/OR visuals, quarto-revealjs-editable for live
  editing, quarto-diagrams for flows/pyramids/cycles/matrices). Extensions need
  `quarto add`; confirm with the user first.

## Assets in this skill

- `assets/style.css`: the complete house stylesheet. Copy as-is.
- `assets/template.qmd`: a minimal skeleton deck demonstrating every
  approved native construct. Start here and replace the content.
- `assets/overflow_check.js`: layout checker (every fragment, every tab, screenshots, exit code).
- `assets/facilitator_guide_template.html`: skeleton for the facilitator guide.

## Platform compatibility

- **Class:** Environment-dependent (needs a CLI/agent with a local shell)
- **Requires:** quarto, and git for publishing. The layout check and PDF export also need Node, decktape and Chrome. The facilitator guide PDF needs Chrome.
- **Load it on:**
  - Claude: drop into `~/.claude/skills/` (Claude Code), or paste this body into a Project's instructions (claude.ai).
  - ChatGPT: paste this body into a Custom GPT or Project. Needs Codex/agent mode with a connected environment for the shell steps.
  - Gemini: create a Gem from this body, or place it under the Gemini CLI. Needs the Gemini CLI for the shell steps.
