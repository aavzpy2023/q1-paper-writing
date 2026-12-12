# Software figures: screenshots and diagrams

Read this when the figure shows a system instead of results: a screenshot of
an interface, an architecture, a pipeline, a data model. `form.md` and
`uncertainty.md` do not apply, because nothing is being estimated. Size,
fonts, colour and provenance still do.

## Contents
1. Which of the two, or neither
2. What each one can claim
3. Screenshots
4. Diagrams
5. Provenance
6. Lint and checklist

## 1. Which of the two, or neither

| The reader needs to see | Figure |
|---|---|
| What a user sees or does | Screenshot |
| How parts connect, or where data goes | Diagram |
| How fast, how accurate, how much | A chart from a results file: `form.md` |
| A list of features or technologies | A table, or a sentence |

A result that the interface happens to plot is still a result. Export its
data and draw the chart with this skill. Do not photograph the dashboard:
its type, colours and interaction were made for a display.

## 2. What each one can claim

- **A screenshot shows that a screen exists and what it contained that day.**
  It is not evidence that the software is usable, fast, complete or correct.
  Those need a user study, a benchmark, a coverage count or a validation.
- **A diagram shows the design the authors describe.** It is not evidence
  that the system scales or is robust.
- **Every number visible in a screenshot is a claim of the paper.** Check
  each one against the data, as if it were typed in the text. Look hardest at
  what the interface computes by itself: totals, percentages, changes against
  a previous period. A card that compares an unfinished year with a complete
  one shows a large drop that never happened, and the reviewer will ask about
  it. Crop it out, filter to a period that compares like with like, or say it
  in the caption.

## 3. Screenshots

**Fix the screen before the capture, not the image after it.** A clipped
label, an overlapping legend or a truncated title is a defect of the
application. Correct it there and capture again. When the screen itself
reads badly and `dataviz` is installed, that skill covers the redesign.

**Capture with a script**, so that the figure can be repeated after the next
release. Any browser automation tool works. Fix these in the script:

- light theme, stated explicitly: dark backgrounds print badly and use ink;
- the interface language of the paper, if the application has it;
- the viewport size and the filters or route being shown;
- a device scale factor of 3 or 4, which is where the resolution comes from;
- a wait for the content to appear, not a fixed delay alone.

**Crop to what the text discusses.** Leave out the browser frame, the
bookmarks, and the menus nobody mentions. One screen per figure is usually
enough; a tour of the application belongs in the supplement.

**Size the crop by its smallest text.** Printed size in points is the CSS
font size times the column width in points, divided by the crop width in CSS
pixels. To keep text at 7 pt or more, the crop can be at most this wide:

| Smallest text that must be read | 85 mm column | 180 mm page width |
|---|---|---|
| 10 px | 344 px | 729 px |
| 12 px | 413 px | 874 px |
| 14 px | 482 px | 1020 px |
| 16 px | 551 px | 1166 px |

When the crop is too wide, narrow the viewport so that a responsive layout
rearranges itself, or zoom the page. A higher scale factor does not help: it
adds pixels and leaves the text the same size on paper. Text inside a chart
of the interface is often the smallest on the screen, so measure that too.

**Resolution**: at least 300 dpi at final size, as PNG or placed inside a
PDF. Never JPEG. Pixels per inch is the scale factor times the crop width in
CSS pixels, divided by the printed width in inches.

**Callouts**: letters (a), (b), (c) beside the element, in reading order,
each one defined in the caption. Draw them as vector text over the image, with
enough contrast to survive grayscale, and never covering what they point at.
No red freehand circles.

**Nothing private in the frame.** Look for names, e-mails, the account that
is signed in, tokens, internal addresses, file paths, and records of real
people, including small counts that could identify someone. Capture with a
demonstration account or with public data. If something must be hidden, cover
it with a solid box in the pixels of the image: blur can be reversed, and a
box drawn as a separate PDF layer can be removed.

**Third-party content**: map tiles, logos and other vendors' interfaces have
their own terms. Keep the attribution that a map requires, and check the
licence as with any borrowed figure.

**The caption** says what the screen is for, defines each letter, and gives
the software version, the capture date, and the filters or dataset shown.

Assembly, with the raw capture kept untouched on disk:

```python
img = plt.imread("raw.png")[y0*S:y1*S, x0*S:x1*S]     # S: device scale factor
fig, ax = ps.figure(width="double", height=(y1 - y0) / (x1 - x0))
ax.set_position([0, 0, 1, 1]); ax.axis("off")
ax.imshow(img, interpolation="none", aspect="auto")   # "none" keeps every pixel in the PDF
```

## 4. Diagrams

**One level of detail per figure.** Either the system and what surrounds it,
or its services, or the steps inside one of them. A figure that mixes a
database server with a function name answers no question well. If two levels
are needed, draw two figures. Past about a dozen boxes, group or split.

**Every arrow means something, and the caption says what.** Choose one
meaning: data flows, A calls B, or A depends on B. "Data flows from A to B"
and "B queries A" point in opposite directions. A second meaning needs a
second line style, defined in the caption. Use no double-headed arrows to
avoid deciding, and no unlabelled connectors.

**Shape and colour are encodings.** One shape per kind of thing (source,
process, store), used the same way in every diagram of the paper. Grey fills
and line weight usually suffice. No vendor logos, icons, shadows or 3-D
cylinders that carry no meaning.

**Draw the system that exists.** Derive each box and each arrow from the code
or the configuration, not from the README or from memory: the services in the
compose file, the tables each step reads and writes, the routes of the
proxy. Pay attention to what documentation tends to omit, such as fallbacks,
imputed data and manual steps. If a fallback changes what the data mean, it
belongs in the figure. Parts that are planned are left out, or drawn apart
and labelled as planned.

**Vector, from a text source that is committed.** Use what the project
already has: TikZ in a LaTeX project, Graphviz, Mermaid exported to PDF, or
matplotlib. A diagram drawn by hand in an editor is acceptable only with its
editable file committed beside it. Generated images are not diagrams: their
labels and arrows correspond to nothing.

**Draw it at its final width**, with text at 8 pt and no scaling on
inclusion. TikZ sets its own natural width, so adjust the spacing until the
PDF measures the column. Keep one reading direction, left to right or top to
bottom, avoid crossings, and do not let box labels hyphenate.

## 5. Provenance

The same `.prov.json` applies. What changes is what counts as an input:

| Figure | Inputs to record | In `extra` |
|---|---|---|
| Screenshot | The raw capture and the capture script | Route, viewport and scale, capture date, application version and commit |
| Diagram | The diagram source, and the code or configuration files it was derived from | Commit of the system described |

With those files listed, the lint reports the diagram as stale when the code
it describes changes. That is a prompt to look at it again, not proof that it
is wrong.

`paper_style.save` writes the record for a screenshot assembled in
matplotlib. For a diagram compiled by another tool, call it from the build
script:

```python
record = ps.provenance(Path("fig02.pdf"), ["fig02.tex", "pipeline/build_panel.py"],
                       None, None, {"system_commit": "..."}, None)
Path("fig02.prov.json").write_text(json.dumps(record, indent=2) + "\n")
```

## 6. Lint and checklist

```
python3 $SKILL_DIR/scripts/lint_figure.py FIG.pdf --kind diagram \
    --width double --venue elsevier --caption caption.txt
```

`--kind diagram` or `--kind screenshot` stops the lint from asking for a
sample size; every other check stays. "No plotted colours could be read" is
expected when the figure is grey or an image. The lint does not measure an
image placed inside a PDF: run `pdfimages -list FIG.pdf` (Poppler) and read
the `x-ppi` column.

By eye, at printed size:

- [ ] The figure supports the sentence that cites it, and nothing more.
- [ ] Screenshot: every visible number checked against the data.
- [ ] Screenshot: nothing clipped, no private data, light theme.
- [ ] Screenshot: smallest text that matters at 7 pt or more, 300 dpi.
- [ ] Screenshot: version, date and filters in the caption.
- [ ] Diagram: one level of detail, every arrow style defined.
- [ ] Diagram: each box and arrow found in the code or configuration.
- [ ] Diagram: vector, source committed, drawn at final width.
- [ ] Letters and line styles all defined in the caption.
