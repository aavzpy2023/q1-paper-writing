# Form: which figure the data ask for

Read this before plotting anything. The question is never "what chart looks
good here" but "what is the structure of this measurement". Work down the
list: category of question, then pairing, then number of observations, then
panels.

## Contents
1. The six categories
2. Pairing decides more than anything else
3. How many observations per group
4. One panel or several
5. Forms to refuse, and what replaces them
6. Worked decisions

## 1. The six categories

Name the category first; it eliminates most of the options.

| What is being shown | Default form | Also usable |
|---|---|---|
| **Amounts** - one value per category | horizontal bars, sorted | dot plot; heatmap for two crossed categories |
| **Distributions** - the shape of many values | histogram, or density with the points under it | ECDF when the exact quantiles matter; Q-Q against a reference distribution |
| **Many distributions at once** | one box or violin per group, points overlaid | ridgelines for many ordered groups; sina or strip plot for few observations |
| **Proportions** - parts of a whole | side-by-side bars of the parts | stacked bar when the total matters and the parts are few; pie only for one whole with two or three slices |
| **x-y relationships** | scatter, with the fit and its band if a fit is claimed | 2-D or hex bins when points overplot; connected line when x is ordered and sampled densely |
| **Uncertainty itself** | the estimate with its interval, level stated | graded intervals; the distribution of the estimate |

Counts, proportions and ratios each have a natural scale. Proportions
belong on 0-1 (or 0-100%) and their axis says so; ratios and
fold-changes belong on a log axis, where 1 is the centre and a halving and a
doubling are the same distance.

## 2. Pairing decides more than anything else

The most common wrong figure in a paper is two independent-looking summaries
placed side by side when the observations are paired - the same subject
before and after, the same fold under two models, the same compound in two
assays. Side-by-side summaries throw away the pairing, which is exactly the
information that makes the comparison strong.

Paired data get one of:

- **the difference**, one point per pair, with its interval: the figure that
  matches the paired test actually reported;
- **connected observations**, one line per pair between the two conditions,
  when the reader should see how many pairs move in each direction;
- **a slope graph**, when there are two time points and the identity of each
  line matters.

If the Methods report a paired test, the figure shows the pairing. A paired
*p*-value under an unpaired-looking figure is a finding a reviewer will
raise, and it is right.

## 3. How many observations per group

- **Up to about 20**: show every observation. A box plot over six points
  invents quartiles the data cannot support; the points are both more honest
  and more informative.
- **20 to a few hundred**: distribution plus points - violin or box with the
  points jittered over it, partially transparent.
- **More than that**: the distribution alone, and say *n*. Add binning (2-D
  or hex) as soon as points overplot in a scatter, because overplotting
  silently turns density into a solid blob.

Never summarise what you can show. A bar with an error bar is the least
informative display of a group of measurements, and it is the one that
invites the reader to misread the bar as the range of the data.

## 4. One panel or several

Small multiples - the same axes repeated across a third variable - are
almost always better than packing more into one panel, and always better
than a third spatial axis. Rules for a multi-panel figure:

- every panel shares the axis ranges whenever the panels are to be compared,
  and the caption says so when they do not;
- panel letters (a), (b), (c) in reading order, defined in the caption;
- one legend for the whole figure, not one per panel;
- panels are aligned on their axes, not on their outer boxes.

Split into separate figures instead when the panels answer different
questions; a figure with two unrelated halves gets one caption that has to
describe two things, and reads as a space-saving measure.

## 5. Forms to refuse, and what replaces them

| Refuse | Why | Use instead |
|---|---|---|
| Bar of a mean with an error bar, few observations | hides *n* and the shape; the bar reads as the range | the observations, with the interval |
| Two bars side by side for paired data | discards the pairing | the difference, or connected pairs |
| Stacked histogram | the upper bars have no common baseline to read from | overlapping densities, or small multiples |
| Pie with many slices, or several pies compared | angles and areas are read poorly | bars of the parts |
| Dual y axes | any conclusion can be manufactured by rescaling one axis | two panels sharing the x axis, or plot the ratio |
| Any 3-D version of a 2-D chart | the projection distorts the very lengths and areas being read | 2-D, with the third variable as colour, size or panel |
| Connected scatterplot of two unordered variables | implies a trajectory the data do not have | scatter, with the ordering shown as colour if it exists |
| A smoothed curve with no band | states a fit and hides its uncertainty | the fit with its confidence band, or the points alone |

## 6. Worked decisions

- *Five models, one accuracy each, 10-fold CV.* Not bars of the mean: the
  folds are paired across models. Per-fold points connected by model, or the
  pairwise differences with intervals.
- *A dose-response per cell line.* Scatter with the fitted curve and its
  band, one panel per cell line, shared axes, dose on a log axis.
- *Composition of a sample across four conditions.* Side-by-side bars of
  each component; stacked only if the total is itself a result.
- *Predicted against observed, 4000 compounds.* Hex bins, not a scatter;
  the identity line drawn, not a regression line, and the metric in the
  corner comes from the results file, not recomputed in the plotting script.

Adapted, in this skill's own words, from the chapter-by-chapter criteria in
Claus O. Wilke, *Fundamentals of Data Visualization* (O'Reilly, 2019),
chapters 5-15; see `../SKILL.md` §Attribution.
