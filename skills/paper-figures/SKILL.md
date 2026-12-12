---
name: paper-figures
description: Build, fix or vet the figures of a scientific paper from results files - pick the form the data support, show uncertainty honestly, and keep every value traceable to the file and the script that produced it. Journal-calibrated output (column width, vector PDF, embedded fonts, grayscale), colour-vision-safe palettes, a matplotlib house style, and a lint for the figure, its caption and its provenance. Also covers software papers: interface screenshots, architecture and pipeline diagrams. Use whenever a figure has to be plotted from results, corrected or checked - "haz la figura 3", "grafica estos resultados", "plot these results", "que grafico uso para esto", "arregla el grafico", "aguanta esta figura a un revisor", "haz el diagrama de la arquitectura" - and before any figure enters a manuscript. Drafts the caption and hands it to paper-writing. Not for prose (paper-writing), reviewing a manuscript (q1-peer-review), auditing the pipeline (science-code-audit), or dashboards and web charts (dataviz).
---

# Paper Figures

A figure is a claim. It is held to the same standard as the sentence that
cites it: it shows what the data support, it says how uncertain that is, and
every value in it can be traced back to the file that produced it. Most
rejected figures are not ugly. They are overstated, or they hide the
uncertainty, or nobody can tell where their numbers came from.

## Paths

`$SKILL_DIR` below is the folder that contains this `SKILL.md` (for example
`~/.claude/skills/paper-figures`, or `.claude/skills/paper-figures` in a
project). Resolve it once and run the scripts from there.

`$PW_DIR` is the folder of the sibling `paper-writing` skill, usually next to
this one. The caption hand-off uses it; skip that step when it is absent.

## The two axes (the core idea)

- **Form follows the data, not the habit.** What the reader needs to see is
  decided by the structure of the measurement - how many groups, paired or
  not, one observation per group or many - never by what is quick to plot or
  what the last paper used. `references/form.md`.
- **Uncertainty is not optional.** A point estimate drawn without its
  uncertainty is an overclaim, and an error bar whose meaning is unstated is
  unreadable. Every figure either shows uncertainty with its definition, or
  says in the caption why the quantity is exact. `references/uncertainty.md`.

The venue sets size, format and font, never what the figure is allowed to
claim. A Q4 figure is drawn to the same standard as a Q1 one; only its
column width and file format change.

The medium decides which skill draws it: paper, PDF or a journal's pages are
this one; a screen - dashboard, web chart, anything with a tooltip, a dark mode
or a hover state - is `dataviz`, whose palette and sizing are tuned for a
display and not for print. Both cannot apply at once, and their colour rules
disagree.

Within a paper, the type of figure decides which rules apply:

| Figure | Rules |
|---|---|
| A chart of results | Phases 0-5 as written |
| A screenshot, or a diagram of a system or pipeline | `references/software_figures.md` replaces Phases 1 and 2; the rest holds, with `--kind` in the lint |
| A screenshot whose screen reads badly | `dataviz` if installed: fix the application, then capture it again |

## Ground rules (why they exist)

- **Nothing is plotted that is not in a file.** Every value comes from a
  results file, a dataset or the output of a script run in this session. No
  illustrative points, no "approximately like this", no example data to show
  the layout, no smoothing of a curve into what it ought to look like. A
  fabricated point in a figure is the same misconduct as a fabricated number
  in the text, and it is harder to catch because nobody retypes a figure.
  If a value is missing, the figure is not drawn: the report says what file
  is needed.
- **The script is the deliverable, not the image.** Every figure is produced
  by a committed script that reads a file and writes the figure. A figure
  edited by hand afterwards - in Illustrator, Inkscape or a notebook cell
  that no longer exists - cannot be regenerated when a reviewer asks for a
  change, and that is where figure/text mismatches come from.
- **Every figure carries a provenance record.** `paper_style.py` writes a
  `.prov.json` sidecar next to the figure: the script, the data files with
  their SHA-256, the row and column selection, the git commit and the time.
  This is what lets `q1-peer-review` and `science-code-audit` confirm that
  the figure and the text report the same numbers.
- **Never hide a sample size.** The number of observations behind every
  element goes in the figure or its caption. A mean of three and a mean of
  three hundred look identical otherwise.
- **The source of a borrowed figure is cited, and its licence checked.**
  A figure taken or adapted from another paper needs the permission its
  publisher requires and an "adapted from" in the caption. Do not reproduce
  a figure whose licence forbids it.

## Modes

Pick from the request; ask only when it is genuinely ambiguous.

| Mode | When | What it does |
|---|---|---|
| `build` (default) | "plot these results", "haz la figura 3" | Phases 0-5: form, uncertainty, script, lint, caption |
| `fix` | "arregla este gráfico", a figure exists and is wrong | Phase 0 light, then 4-5 on the existing figure, with a change list |
| `review` | "aguanta esta figura", no rebuilding wanted | Phase 4 only: the checklist, and a findings report. No files written |
| `style` | "ponme el estilo de la revista" | `paper_style.py` only: re-emit existing figures at the target size and format |

`review` is the mode the `gauntlet` loop and `q1-peer-review` call. It never
edits the figure; it reports.

## Phase 0 - Intake

Establish, and write down what is still unknown:

1. **The claim.** One sentence: what the reader should conclude from this
   figure. If it cannot be stated, the figure has no job and the plan is
   wrong, not the plotting.
2. **The file and the columns.** The absolute path of the results file, and
   which columns carry the quantity, the grouping and the uncertainty. Read
   its header and a few rows before deciding anything.
3. **The structure of the measurement.** Number of groups; paired or
   independent; observations per group; whether values are counts,
   proportions, ratios or unbounded quantities; the unit of every axis.
4. **The venue.** Journal or conference, to fix column width, file format,
   maximum figure count and whether colour costs money. If unknown, ask
   once; if the user does not know, use single-column 85 mm, vector PDF, and
   say so in the report.
5. **Where it goes.** Main text or supplement, and the figure number, so the
   caption and the `\label` match the manuscript.

If the results file does not contain the uncertainty (only means), say so
now: either the script that produced it is rerun to emit the spread, or the
figure shows the individual observations instead. Do not plot bare means and
move on.

## Phase 1 - Choose the form

Follow `references/form.md`. Decide in this order:

1. What is being shown: an amount, a distribution, a proportion, an x-y
   relationship, a time course, or uncertainty itself.
2. Whether the data are paired. Paired data get a paired display (the
   difference, or connected observations), never two independent summaries
   side by side.
3. How many observations per group. Up to about twenty, show them all.
4. Whether one panel or several. Small multiples beat a crowded panel and
   always beat a third spatial axis.

Write the chosen form and the rejected alternative in the report, with the
reason. "Bar chart because that is what the data are" is not a reason.

## Phase 2 - Decide the uncertainty

Follow `references/uncertainty.md`. This phase cannot be skipped.

1. Name the quantity: standard deviation, standard error, or confidence
   interval at a stated level. These are different lengths for the same
   data, so the caption states which one and, for an interval, its level.
2. Prefer showing the distribution over a summary with a bar, when there are
   enough observations.
3. If the figure is about a difference between groups, plot the difference
   with its interval. Do not leave the reader to compare two overlapping
   bars: overlap is not a test.
4. For a fitted curve or regression, draw its confidence band, and keep the
   band's meaning in the caption.

## Phase 3 - Build

1. Import the house style from `$SKILL_DIR/scripts/paper_style.py` and open
   the figure at the venue's width:
   `fig, ax = paper_style.figure(width="single", height=0.72, venue="elsevier")`.
2. Write one script per figure, named for the figure, next to the project's
   other scripts and reading only from its results files. Follow the
   project's existing conventions: if the pipeline is numbered
   (`02_cv.py`, `03_stats.py`), the figure script continues the numbering.
3. Save through `paper_style.save(fig, path, data=[...], rows=...)`, which
   writes the figure and its `.prov.json` in one step.
4. Mark in the script, as `# DUDA:`, any choice that needed a judgement the
   files could not settle, so the author sees it in review.

Deterministic output: set the seed for anything jittered, and keep it in the
provenance record, or the figure changes on every run and the diff is noise.

## Phase 4 - Check, and loop until clean

Run the lint, then read the checklist by eye. The lint catches the
mechanical half only.

```
python3 $SKILL_DIR/scripts/lint_figure.py FIG.pdf \
    --width single --venue elsevier \
    --caption caption.txt --provenance FIG.prov.json
```

It reports on: format and vector-ness, physical size against the target
column width and the implied scaling, effective resolution for raster files,
embedded versus bitmap fonts, the smallest font size once scaled, palette
distinguishability under the three common colour-vision deficiencies and in
grayscale, whether the caption defines its error bars and states *n*, and
whether the provenance record exists and points at files that exist. Exit 0
when nothing is blocking, 1 when something is. Pass `--kind diagram` or
`--kind screenshot` for a figure that plots no sample.

Then go through `references/design.md` by eye: proportional ink, axes that
start where they must, labels large enough at print size, no decoration
carrying no information, no third spatial axis, panel letters all defined.
And `references/output.md` for format, size and fonts.

Loop until the lint is clean. Three rounds on the same finding means the
form is wrong, not the styling: go back to Phase 1.

## Phase 5 - Caption and report

1. **Draft the caption** following `references/design.md` §Captions: title
   first as a short assertion, then what each panel, axis, colour and marker
   is, then what the error bars or bands represent and *n*, then the data
   source. No interpretation the figure does not show.
2. **Hand it to `paper-writing`** when that skill is installed: the caption
   is part of the manuscript and goes through its prose lint and its
   claim-evidence matrix, not through this one. Keep the figure's numbers and
   the text's numbers in the same macro file where the project has one.
3. **Report**, in this order: the figure and its provenance file; the form
   chosen and what was rejected; the uncertainty shown and its definition;
   lint findings fixed; every `DUDA` left for the author; and what the figure
   does not show that a reviewer may ask for.

Finish with a short plain-technical-language summary: what the figure now
claims, and the one thing most likely to be challenged.

## Attribution

The visualization criteria in `references/` restate, in this skill's own
words and adapted to matplotlib and to journal production, principles set
out in Claus O. Wilke, *Fundamentals of Data Visualization* (O'Reilly, 2019;
full manuscript at <https://clauswilke.com/dataviz/>), whose online edition
is licensed CC BY-NC-ND 4.0. No text, figure or code from that book is
reproduced here. Cite it when the choices in a figure need a reference.
