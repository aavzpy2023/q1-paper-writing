# Rigor tiers: what the quartile changes, and how to estimate the tier the evidence supports

## Contents
1. The two axes
2. What the declared tier changes
3. Criteria for the estimate (C1-C9)
4. Turning scores into an estimate
5. Gap severity for the declared tier
6. Mismatch protocol
7. Proceedings, categories and unranked venues

## 1. The two axes

- **Prose quality is always Q1.** Structure, precision, paragraph logic and
  economy are the same whatever the target. A Q3 paper written to Q1 standard
  goes through review with less friction; there is nothing to gain from
  writing it worse.
- **Claim strength always follows the evidence.** Writing for a higher tier
  never inflates a claim. The verb, the scope and the novelty statement are
  set by what the results show (see `style.md`, claim ladder), not by the
  venue.

The declared tier therefore governs neither of those. It governs what the
paper is *expected to contain*, and so what counts as a gap.

## 2. What the declared tier changes

| Aspect | Q1 | Q2 | Q3 | Q4 / unranked |
|---|---|---|---|---|
| Gap report | every criterion below Q1 is reported; C1-C4 gaps are blocking | C2, C4 gaps blocking; rest advisory | only validity defects blocking | only validity defects blocking |
| Positioning (Intro, Discussion) | the closest competing work of the last few years is named and contrasted with numbers; the gap is one readers across the journal's category recognise, not only the subfield | closest work named and contrasted | main prior work cited | key references |
| Why it matters | stated for the category's readership: what a reader outside the subfield should take away | for specialists | for the application | for the application |
| Discussion | alternative explanations weighed against the evidence; comparison with named prior values; implications for practice; limitations tied to the claims they qualify | comparison with prior work; limitations | interpretation + limitations | interpretation + limitations |
| Statistics in text | every headline number with uncertainty and n; every comparison with its test; equivalence when claiming "no difference" | uncertainty on headline numbers; tests on the main comparison | as available | as available |
| Reproducibility statements | repository, version/DOI, licence, what reproduces what | repository or data statement | data/code statement | data statement |
| Density | no paragraph that a specialist would skip; supplementary material carries the detail | same | same | same |

Validity defects (leakage, tuning on the test set, a metric that is not the
one claimed, an unreproducible headline number) are blocking at **every**
tier. They make the result wrong, not small, and a Q4 reviewer rejects them too.

## 3. Criteria for the estimate

Score each criterion with the highest tier whose description it meets, and
cite the evidence (table, figure, macro, file) for the score. Field norms
matter: "large data" in a 300-compound medicinal-chemistry series and in an
image benchmark are different things. When the venue is known, check two or
three recent papers it published on the same kind of problem and calibrate
against them.

| # | Criterion | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|
| C1 | Contribution | a result specialists would cite: a method that changes practice, a decisive test of an open question, a new resource, or a finding that corrects the field; stated against named closest work | a clear advance on a known problem; useful but incremental | sound application of established methods to a new system or dataset | replication, local data, case study |
| C2 | Validation design | test data independent of every modelling decision; held out along the axis the claim generalises over (scaffold, time, site, external cohort); leakage controlled and shown | nested CV or a clean held-out set; leakage controlled; external test desirable | one held-out split or CV; no evident leakage | internal validation only |
| C3 | Baselines and ablations | strongest current methods tuned with the same budget, plus simple baselines; an ablation for every component claimed to matter | relevant baselines tuned; the key ablation | a few standard baselines | none or one |
| C4 | Statistics and uncertainty | uncertainty over repeats with n on every headline number; paired tests with multiple-comparison correction; effect sizes; equivalence tests for "no difference" claims | SD over repeats; tests on the main comparisons | SD or a single run with some variance estimate | point estimates |
| C5 | Data | curated, documented provenance and processing, size and diversity adequate for the claim by field norms | adequate, documented | modest, single source | small or unclear provenance |
| C6 | Scope of generalisation | several datasets, targets or conditions, or a principled argument why one suffices | two, or one strong | one | one small |
| C7 | Reproducibility | code and data public (or a justified restriction), environment pinned, seeds, scripts regenerate tables and figures | code or data public | on request | none |
| C8 | Positioning | seminal and recent work, including competing approaches, described accurately | adequate coverage | basic | minimal |
| C9 | Significance | changes what others do or believe; matters beyond the subfield | specialists will use it | useful to a niche or an application | local relevance |

## 4. Turning scores into an estimate

Split the criteria by how they can move:

- **Structural** (C1, C2, C5, C6): fixed by the study design and data. Fixing
  them means a new study or a different claim.
- **Closable** (C3, C4, C7, C8): can usually be raised before submission
  with an extra baseline, uncertainty estimates, a paired test, publishing
  the code, or a literature pass.
- **Judgment** (C9, and part of C1): the model judges these poorly. It cannot
  see what a field's community values or has already seen.

Estimate = the lowest tier among the structural criteria, then state which
closable gaps sit between the current state and the next tier up. Report C9
separately, flagged as low-confidence. Write the estimate as a range
when criteria disagree ("Q2, Q1 if the external test holds across targets").

Always present it as an estimate. Editors and reviewers decide, and a paper
is often rejected from one venue and accepted at a similar one. For a
sharper estimate the user can run `q1-peer-review` in `variance N` mode,
which simulates several referees and reports a distribution of decisions.

## 5. Gap severity for the declared tier

For each criterion, compare its score with the declared tier:

- **blocking**: a validity defect at any tier, or a criterion the declared
  tier marks as blocking (§2) that sits below that tier. Reviewers at that
  venue are likely to reject or ask for major revision on it alone.
- **advisory**: below the declared tier, but reviewers at that venue usually
  ask for it as a revision rather than reject on it.
- **met**.

List each gap with what would close it and roughly what that costs (a
rerun, a new experiment, a text change). Do not pad the list. A gap matters
only if a reviewer at the declared venue would care about it.

## 6. Mismatch protocol

After the estimate, compare it with the declared tier. If they differ,
stop once, before planning the section, and put the choice to the user
(AskUserQuestion when available).

**Evidence above the declared tier** (declared Q3, evidence near Q1):
- name the Q1-level criteria already met, each with its evidence;
- name the closable gaps that separate it from Q1, with their cost;
- ask: raise the target, or keep the declared tier. Deadline, the venue
  already chosen, or strategy are all valid reasons to keep it.

**Evidence below the declared tier** (declared Q1, evidence near Q3):
- list the blocking gaps for the declared tier;
- offer four options: (a) add the missing analysis or experiment;
  (b) lower the target; (c) reframe to a narrower claim that does meet the
  declared tier (often the strongest move: the most rigorous part of the
  work becomes the contribution); (d) keep the target and write anyway, with
  the gaps in the report.

Whatever the user picks, the prose stays Q1 and the claims stay matched
to the evidence. Changing the tier changes the gap report, the depth of
positioning and the discussion, not the quality of the sentences. So a
change of tier never requires rewriting text already written to this
standard.

If nobody can be asked (an unattended run), keep the declared tier, write
the text, and put the question at the top of the gap report.

If the mismatch only becomes visible mid-draft (a result turns out stronger
or weaker than the inventory suggested), note it and raise it when the
section is finished. Don't interrupt the draft.

## 7. Proceedings, categories and unranked venues

- **Conferences.** Rigor follows the conference ranking (CORE A*, A, B, C;
  or the field's own: GII-GRIN-SCIE, Qualis, CCF), not the SJR quartile of the
  proceedings *series*. LNCS, CEUR-WS and similar series get one SJR quartile
  for thousands of unrelated events. Rough mapping of the bar: A* ≈ Q1 with
  extra weight on C1 and C3 (novelty and comparison with the strongest
  methods); A ≈ Q1/Q2; B ≈ Q2/Q3; C ≈ Q3/Q4; workshops ≈ Q4, where new
  ideas count more than complete validation. Page limits replace word limits
  and are hard. Related work is usually its own section, and an explicit
  contributions list in the Introduction is expected.
- **Categories.** A quartile belongs to a journal in a category (JCR or SJR,
  which can disagree). The same journal can be Q1 in one category and Q2 in
  another. If the venue is known and its quartiles differ by category or
  index, say so in one line and calibrate to the one the user named.
- **Unranked or not indexed.** Use the Q4 bar unless the user says otherwise.
