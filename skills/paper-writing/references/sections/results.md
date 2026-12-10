# Results (and figure/table captions)

**Purpose**: present the evidence for each claim, in the order of the
argument, so that a reader who skips the Discussion still knows what was
found and how sure to be.

**Inputs**: result tables (CSV, Excel, JSON), generated macros if any,
figures and their source data, the claim-evidence matrix. Use only numbers that exist in these files.

## Structure

- Order by the argument, not by the chronology of the work. Each subsection
  answers one question, and its heading can state the answer ("Leakage
  explains the reported gain").
- Each paragraph: a topic sentence that states the finding → the numbers
  that support it (effect, uncertainty, n, test) → the pointer to the
  figure or table.
- Finding first, figure second: "Removing the feature-importance leak
  lowered R2 from X to Y (Figure 2)", not "Figure 2 shows the R2 values of
  the different variants".
- Report negative and null results as plainly as positive ones. They are
  often the most cited part.

## Numbers

- Effect size + uncertainty + n, and the test when comparing. A p-value
  without the effect is not a result.
- Every value comes from a project file (CSV, Excel, results JSON, or a
  generated macro in LaTeX projects) and is recorded in the values ledger.
  If a number the text needs is in no file, leave a visible `[VALUE: ...]`
  placeholder and list it. Never estimate or round from memory.
- Precision consistent with the uncertainty, and the same everywhere.
- Don't narrate a table number by number. Give the pattern and the one or
  two comparisons that matter; the table carries the rest.

## Interpretation

Keep it minimal: enough for the reader to see why the next analysis follows
("Because the gap could reflect scaffold overlap, we repeated the
comparison on scaffold splits"). Mechanisms, comparison with prior work and
implications go to the Discussion, unless the venue uses a combined Results
and Discussion.

## Captions

Self-contained: a reader looking only at the figure understands it.
- First sentence: what is shown, or the finding.
- Then: what each panel, axis, colour and marker is; what the error bars or
  bands are (SD, SE, 95% CI) and over what n; the abbreviations used.
- No interpretation beyond what the figure itself shows.

## Tier deltas

- **Q1**: every headline comparison has uncertainty and a test; ablations
  and sensitivity analyses are reported (main text or supplement, with a
  pointer); "no difference" claims have an equivalence test.
- **Q2**: uncertainty and tests on the main comparisons.
- **Q3-Q4**: as the data allow. Say plainly what was not tested.

## Failure modes

- Commentary words ("interestingly", "remarkably", "clearly") instead of
  numbers.
- "Significant" without a test.
- Over-precise values (0.8347).
- A result that appears only in the Discussion or the Abstract.
- Different values for the same quantity across text, tables and figures.
