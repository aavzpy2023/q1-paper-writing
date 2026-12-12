# Design: the mechanical faults a reviewer sees first

Read this in Phase 4, by eye, after the lint. These are the faults that a
reader registers before reading the caption, and most of them are decided by
one line of plotting code.

## Contents
1. Proportional ink
2. Colour
3. Legibility at print size
4. No third spatial axis
5. Data and context
6. Redundant coding
7. Captions
8. Tables

## 1. Proportional ink

Where a quantity is shown by the size of a shaded shape, the shaded area
must be proportional to the quantity. Everything below follows from that:

- **Bars on a linear axis start at zero.** No exceptions, including "to show
  the detail". If the detail needs showing, use points, which encode by
  position and carry no area to misread.
- **Bars on a log axis start at one.** A log bar shows a ratio, and one is
  where the ratio is null. A log bar starting at an arbitrary value encodes
  nothing. In practice, prefer dots for amounts on a log axis.
- **Negative values go downward from zero**, not as bars of absolute value
  with a sign in the label.
- **Filled areas under a line** obey the same rule as bars: if the area is
  shaded, the axis starts at zero, or the fill goes.
- **A shaded difference is allowed only when the difference is the stated
  quantity** - change from baseline, deviation from a reference - and the
  axis is labelled as that difference.

Points, lines and dots encode by position, not area, so a truncated axis is
legitimate for them, and often necessary. Say in the caption when an axis is
truncated and a reader might assume otherwise.

## 2. Colour

Colour is an encoding, not decoration. If removing the colour loses no
information, the colour should not be there.

- **Qualitative, for categories**: three to five colours work well; past
  about eight, matching swatch to category is a chore the reader will not
  do. Label the elements directly instead - at the end of each line, next to
  each cluster - and drop the legend.
- **Sequential, for an ordered quantity**: monotonic in lightness, so it
  survives grayscale and so the order is readable without the legend.
- **Diverging, only when there is a real midpoint**: zero, no change, a
  control. Centre it on that value, or the figure lies about which side a
  value is on.
- **Never a rainbow or jet scale for continuous data.** It is not monotonic,
  it nearly closes on itself so the highest and lowest values look similar,
  and its bands invent features at the boundaries between hues.
- **Colour-vision deficiency**: avoid red against green (red-green CVD) and
  blue against green (tritanomaly) as the only distinction between two
  series. Check every figure through a simulator - `lint_figure.py` does
  this for the palette it can extract.
- **Grayscale**: many readers print in black and white, and some journals
  still charge for colour. Every series must remain identifiable without
  colour, which means a second channel (see §6).
- **Avoid large areas of saturated colour**; they fatigue the eye and make
  the adjacent elements hard to judge. Saturation is for small marks.
- **Keep coloured elements large enough to see the colour.** Thin lines and
  small points lose their hue, badly so under CVD.

The default qualitative palette in `scripts/paper_style.py` is Okabe-Ito,
eight colours chosen to stay distinguishable under the common CVDs:
`#E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7 #000000`.

It is colour-vision-safe but **not** grayscale-safe: three of its pairs
collapse to nearly the same lightness, so `lint_figure.py` reports them on
every figure that uses more than two series. That is expected, and the
answer is not a different palette but the second channel in §6 -
`paper_style.style_series(n)` returns colour, marker and dash together.

## 3. Legibility at print size

The figure is read at its printed width, not at the size it fills your
screen. A figure drawn at default settings and then scaled down to one
column has labels nobody can read.

- Draw the figure at its final physical size from the start, never by
  exporting large and scaling down: scaling divides every font size.
- Minimum effective font size after any scaling: 7 pt, with 8 pt a safer
  floor. Axis titles, tick labels and legend text all count.
- Do not accept the plotting library's defaults. Matplotlib's defaults are
  tuned for a 6.4 x 4.8 inch screen figure, not an 85 mm column.
- When text is enlarged, enlarge the marks with it, or the figure becomes
  text with a few dots in it.
- Check it: view the figure at one or two inches wide, or print the page. If
  a label is unreadable there, it is unreadable in the journal.
- Use the same font family as the manuscript body text where the journal
  allows it, and a sans-serif at these sizes.

## 4. No third spatial axis

No 3-D bars, 3-D pies, 3-D columns, ribbons or shaded 3-D surfaces standing
in for a 2-D chart. The projection changes the lengths and areas the reader
is being asked to compare: slices nearer the viewer read as larger, stacked
bars read as shorter than their value, and a 3-D scatter cannot be inverted
back to coordinates by eye.

Map the third variable to colour, to marker size, or to a panel. The
exceptions are genuine three-dimensional objects - a molecular structure, a
terrain, an anatomical volume - and interactive or rotating displays, which
a paper does not have.

## 5. Data and context

Strip anything that encodes nothing: background fills, heavy grid lines,
boxes around legends, drop shadows, gradient fills, redundant tick marks,
borders on every bar. Keep the context that supports reading: a light grid
where values must be read off, a reference line at zero or at the identity,
the axis ranges that make panels comparable.

The balance is not "minimum ink": a lone pair of axes with no grid is as
hard to read off as a grid-covered one. The test is whether each element
helps a reader extract a value or a comparison.

## 6. Redundant coding

Encode the same distinction twice whenever the figure must survive
grayscale, CVD and a bad projector:

- lines: colour plus dash pattern;
- points: colour plus marker shape;
- series: colour plus a direct label.

Redundant coding is also what lets a figure keep working after a journal
converts it to grayscale without asking.

## 7. Captions

- The caption begins with a **title**, not a description: a short assertion
  of what the figure shows, as a phrase or a short sentence. One title per
  figure.
- Then the mechanics, in order: what each panel is, what each axis is with
  its unit, what the colours and markers encode, what the error bars or
  bands represent and at what level, and *n*.
- Then the source of the data if it is not the paper's own.
- Figure captions go **below** the figure; table captions go **above** the
  table.
- The caption is self-contained: a reader who sees only the figure and its
  caption understands it. It carries no interpretation the figure does not
  show - that belongs in the Results prose.
- Every axis and legend is labelled, with units for numerical variables.
  Omit a title only where the labels speak for themselves (country names,
  years, "female"/"male"), and do not label the obvious twice.
- Panel letters are defined in the caption, in the order they are read.

The caption's prose is written and linted by `paper-writing`; this file
fixes what it must contain.

## 8. Tables

A table in a paper is a figure with a different encoding, and it has its own
conventions:

1. No vertical rules.
2. No horizontal rules between data rows; a rule under the header and
   around the table is fine. Use light row shading if rows need separating.
3. Text columns left-aligned.
4. Numeric columns right-aligned, with the same number of decimals down the
   whole column.
5. Single-character columns centred.
6. Headers aligned with the data beneath them.

Decimals carry a claim about precision: do not report more digits than the
measurement supports, and keep the digits consistent between the table, the
figure and the text.

Adapted, in this skill's own words, from Claus O. Wilke, *Fundamentals of
Data Visualization* (O'Reilly, 2019), chapters 17-26; see `../SKILL.md`
§Attribution.
