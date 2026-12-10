# Title, abstract, highlights, keywords

Write these last. They summarise a paper that has to exist first, and every
number in them must already appear in Results.

**Inputs**: the claim-evidence matrix, the Results and Discussion as they
stand now, the venue's limits (00_intake.md), and the values ledger (or macros)
for the headline numbers.

## Title

- Carry the finding or the question, plus the system: "<Method A> matches
  <method B> on <system> once <confound> is removed" says more than "A
  comparative study of <methods> for <system>". The finding must be one the
  Results actually show.
- About 10-15 words, or the venue's limit. No "Novel", "Towards",
  "Comprehensive", "Unlocking", "Insights into". Use a colon only when the
  second part adds the system or the method, never for a slogan.
- Acronyms only if the field's readers all know them (DNA, PCR, QSAR in a
  cheminformatics journal).
- Offer 2-3 options that differ in emphasis (finding-first, question-first,
  method-first). The title is an author decision.

## Abstract

Unstructured (most journals). Five moves, roughly one to three sentences
each:

1. **Problem and gap**: specific, not "In recent years". What is unknown
   or wrong, and why it matters.
2. **What was done**: design, data (n), the key methodological safeguard.
3. **Main results**: the numbers that carry the claim, with uncertainty
   and the comparison that matters.
4. **Secondary results** that change the reading of the main one (a
   condition where it fails, the size of a confound).
5. **Implication and scope**: what a reader should now do or believe, and
   within which limits.

Structured: use exactly the venue's headings (Background/Methods/Results/
Conclusions, or Purpose/Methods/Results/Conclusions...). Same content.

Rules:
- Within the word limit. The lint reports words with `--max-words`.
- Every number appears in Results with the same value and precision, and
  its ledger entry is the same one Results uses (or the same macro, in
  LaTeX projects).
- No citations, figures or tables unless the venue allows them. Define
  acronyms again in the abstract.
- The scope sentence belongs in the abstract. A Q1 abstract that hides its
  limits gets caught by the first reviewer who reads Results.
- **Tier**: at Q1, the contribution must be clear by the third sentence, and
  a reader from the category (not only the subfield) must get why it
  matters. At every tier the claim matches the evidence.

## Highlights

Check the venue (Elsevier: 3-5 bullets, ≤ 85 characters each including
spaces). Each bullet is a finding, not a topic: "Removing <the leaks> cut the
reported <metric> by <amount from the results>", not "Leakage analysis of
QSAR models".

## Keywords

Usually 4-6. Don't repeat words already in the title, since indexing already
has them. Cover method, system and problem. Use the field's controlled
vocabulary when the venue asks for it (MeSH, ACM CCS).

## Graphical abstract / TOC text

One sentence that states the finding. Describe the image only if the venue
asks.
