# Uncertainty: the half that gets papers rejected

Read this for every figure that shows an estimate. A figure without
uncertainty is a claim without a hedge, and an error bar whose definition is
missing cannot be read at all - the same data give three different bar
lengths depending on which quantity was drawn.

## Contents
1. Name the quantity, always
2. Show the data before showing a summary
3. Differences, not overlapping bars
4. Fits and bands
5. Graded intervals and other richer displays
6. Probabilities as frequencies
7. The checklist

## 1. Name the quantity, always

Three quantities are drawn with the same glyph and mean different things:

- **standard deviation** - the spread of the observations. Does not shrink
  as *n* grows. Use it to describe the sample.
- **standard error** - the uncertainty of the estimate, roughly the standard
  deviation divided by the square root of *n*. Shrinks as *n* grows.
- **confidence interval** - an interval at a stated level, roughly twice the
  standard error for 95% with a normal approximation. Use it to support a
  comparison.

Rules:

- The caption names which one it is, and for an interval its level: "error
  bars are 95% confidence intervals", not "error bars show variability".
- *n* appears in the figure or the caption, per group.
- Never mix two of them in one figure. If a figure needs both the spread and
  the precision, draw the observations for the spread and the interval for
  the precision, and say which is which.
- An interval that was bootstrapped, or that comes from a model, says so:
  the method is part of the definition.

Readers routinely take a plain error bar as the minimum and maximum of the
data, or as a hard limit on the estimate. That misreading is the default, so
the definition has to be explicit.

## 2. Show the data before showing a summary

With a workable number of observations, the observations themselves are the
best uncertainty display: they carry the spread, the sample size, the
outliers and the shape, none of which survive a mean and a bar. Put the
interval on top of the points rather than instead of them.

If the results file holds only means, the figure cannot show uncertainty.
Two honest ways out, in this order: rerun the step that produced the file so
it emits the per-observation values or the interval, or plot the individual
values from the raw results. The dishonest way out is to draw the means
alone and let the figure imply precision it never established.

## 3. Differences, not overlapping bars

Whether two error bars overlap is not a test, and the rules of thumb
attached to it are unreliable in both directions. When the claim is that two
groups differ:

- plot the **difference** with its confidence interval, and let the reader
  see whether it excludes zero;
- the interval shown is the one from the test actually reported in the
  Methods - paired if the test was paired;
- no significance stars without naming the test, the correction for multiple
  comparisons, and *n*, in the caption. Stars with no test behind them are a
  finding, not decoration.

A figure of per-group means and a *p*-value in the caption are two different
claims stapled together. The figure of the difference is one claim, and it
is the one the paper is making.

## 4. Fits and bands

- A regression or smoothed curve is drawn with its confidence band. A curve
  with no band asserts a shape with no tolerance.
- The band's meaning goes in the caption: confidence band for the mean,
  prediction interval, or the spread of sampled fits - these are very
  different widths.
- For a straight-line fit the band is narrowest at the centre of the data
  and widens outward; a band of constant width is a sign it was drawn by
  hand or by an unrelated method.
- Never extend a fit or its band past the range of the data. Extrapolation
  drawn to the edge of the axes is read as supported.
- Uncertainty in a non-linear fit is not only vertical: the plausible curves
  also change shape. When that matters, draw a sample of fitted curves
  instead of one curve and a band.

## 5. Graded intervals and other richer displays

- **Graded intervals**: the same estimate with two or three levels drawn as
  nested segments, heavier for the lower level. Honest and compact, at the
  cost of visual noise; good for a small number of estimates, poor for a
  crowded panel, where a single named level is clearer.
- **Interval plus distribution** (an "eye" or "half-eye": a violin or
  ridgeline with the interval drawn through it): use when both the shape of
  the posterior or bootstrap distribution and a precise interval matter.
- **Quantile dot plots**: the distribution as a moderate number of dots, so
  the reader can count outcomes. Keep the number of dots small enough to be
  countable; too many and they read as a continuous shape, which defeats the
  purpose.
- **Confidence strips and gradients**: show the whole distribution but are
  hard to read off by eye; prefer them only where a precise reading is not
  the point.

## 6. Probabilities as frequencies

A probability stated as a count of outcomes - "in 100 runs, the model failed
in 7" - is read more accurately than the same probability as a decimal, and
a grid of 100 marks with 7 of them highlighted is read more accurately
still. Use frequency framing for any figure whose job is to communicate risk
or failure rate to a reader who is not a statistician, including in a
discussion or a cover letter.

## 7. The checklist

Before the figure leaves Phase 2:

- [ ] Every interval or bar has a named quantity, and a level if it is an
      interval.
- [ ] *n* is in the figure or the caption, per group.
- [ ] The observations are shown unless there are too many to show.
- [ ] A claimed difference is drawn as a difference with its interval.
- [ ] The interval matches the test reported in the Methods, pairing
      included.
- [ ] Significance marks, if any, name the test and the correction.
- [ ] Every fitted curve has a band, defined in the caption, and stops at
      the data.
- [ ] No figure mixes standard deviation and standard error.
- [ ] If the quantity is exact and has no uncertainty - a count, a
      configuration, a cost in a deterministic model - the caption says so.

Adapted, in this skill's own words, from Claus O. Wilke, *Fundamentals of
Data Visualization* (O'Reilly, 2019), chapter 16; see `../SKILL.md`
§Attribution.
