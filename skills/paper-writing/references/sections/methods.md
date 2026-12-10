# Methods (Materials and Methods, Experimental, Computational Details)

**Purpose**: let a competent reader rerun the work and judge every choice
that could have changed the result.

**Inputs**: the code, configs and logs. These are the source of truth: the
text describes what the code does, not what was intended. Also the data
files and any generated values (counts at each curation step, parameters),
and the reporting guideline that fits the study type (`q1-peer-review`'s
`references/reporting_guidelines.md` if installed: TRIPOD+AI, DOME, REFORMS,
OECD QSAR principles, CONSORT, STROBE...).

## Structure

Follow the pipeline order, and mirror the subsection names Results will
use, so a reader can jump from a result to its method. Typical blocks:
data (source, retrieval date or version, curation with counts at each step,
final n) → representations or measurements → models or procedures →
validation design → statistics → software and availability.

For each block, give:
- **what** was done;
- **how**, in enough detail to rerun it: software and version, parameters,
  seeds, thresholds, the exact split procedure;
- **why**, in one clause, for any choice that is non-standard or that a
  reviewer could suspect of being tuned to the result.

## Validation design (the part reviewers read hardest)

- State the split as the axis the claim generalises over (random, scaffold,
  time, external), and why that axis fits the claim.
- State where each decision was made: feature selection, hyperparameter
  search, thresholds, model choice. Each happens inside the training part of
  the split that is evaluated, never on the test part. For nested CV, name
  both loops and what each one chooses.
- Say what n is for every statistic (molecules, folds, repeats, seeds), so
  readers can tell which numbers are independent.
- Name the tests, the correction for multiple comparisons, and the
  equivalence margin with its justification if equivalence is claimed.

## When text and code disagree

Read the code before describing a step. If the existing Methods text says
something the code does not do, report it in the notes and ask. Don't
silently write either version. That disagreement is a finding for
`science-code-audit`.

## Tier deltas

- **Q1/Q2**: a reporting-guideline checklist is often required at
  submission. Write so that every applicable item has a sentence. Give full
  parameters in the supplement, with a pointer from the text.
- **Q3/Q4**: same reproducibility standard. Less justification is expected
  for standard choices.

## Failure modes

- "Standard preprocessing was applied." (Which steps, with which tool?)
- Parameters given for the final model but not for the search.
- A curation narrative with no counts.
- Describing an intended procedure the code does not implement.
- Results or interpretation inside Methods.
- Methods for analyses that appear nowhere in Results, and the reverse.

Past tense. Passive is fine where the actor is irrelevant.
