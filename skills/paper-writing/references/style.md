# Style: Q1 prose that does not read as generated

Read this before writing the first sentence of any section, every time.
The lint (`scripts/lint_prose.py`) catches vocabulary and some structure.
Most of what makes text sound machine-written is not vocabulary, and the
lint cannot see it. This file is about that part.

## Contents
1. What Q1 prose is
2. Specific beats evaluative
3. The claim ladder
4. Sentence and paragraph mechanics
5. Rhythm
6. Terms, numbers, tense, voice
7. What generated text looks like, and what to do instead
8. Before and after

## 1. What Q1 prose is

A specialist reads it once and knows what was done, what was found, how
sure the authors are, and why it matters. Nothing has to be re-read, and no
sentence could be deleted without losing information. The writing is
confident about what the data show and plain about what they do not.
Q1 papers rarely contain adjectives of praise. Their force comes from
numbers, comparisons, and an exact statement of scope.

## 2. Specific beats evaluative

Every evaluative word ("robust", "significant", "effective", "promising",
"comprehensive", "powerful") is an IOU for a measurement. Pay it: replace
the word with the measurement, the comparison, or the condition.

- "The model is robust." -> "Across <n> seeds and <k> split strategies,
  R2 varied by at most <value from the results>."
- "a comprehensive benchmark" -> "<n> models on <k> targets"
- "significantly better" without a test -> "<difference> higher in R2" or,
  with a test, "higher in R2 (<difference>; Holm-adjusted p = <p>)"
- "promising results" -> what was shown, plus what remains untested

When a banned word is removed, don't swap in a synonym of the same
emptiness ("crucial" -> "critical" -> "essential"). Replace it with content:
what fails without it, by how much, compared with what.

**The swap test.** If a sentence could appear unchanged in another paper on
another topic ("Machine learning has emerged as a powerful tool in drug
discovery"), it carries no information. Rewrite it around a fact only this
paper has, or delete it.

## 3. The claim ladder

Choose the verb from the evidence, never from the venue.

| Evidence | Verbs |
|---|---|
| Direct test, independent data, effect large relative to its uncertainty | show, demonstrate, establish |
| Direct test, one dataset or modest effect | find, observe; "in this data set" |
| Indirect, correlational, or one of several explanations | indicate, suggest, is consistent with |
| Not tested here | we hypothesise, a possible explanation is, would predict |

- One hedge per claim. "may potentially suggest" is three hedges and reads
  as evasion.
- "No difference" needs an equivalence test or a stated margin. Without
  one, write "we found no evidence of a difference (p = ...)" and give the
  interval.
- Scope goes in the same sentence as the claim: "on this target", "for
  random splits", "within the applicability domain".
- Limitations are stated as facts with consequences, not apologies: "The
  data come from one assay type, so the ranking may not transfer to
  cell-based potency" instead of "Unfortunately, a limitation of this study
  is that...".

## 4. Sentence and paragraph mechanics

Readers' expectations decide what they take from a sentence. This follows
Gopen & Swan (1990).

- **Subject and verb early and close together.** Do not make the reader
  hold a 25-word subject before the verb arrives.
- **Old before new.** Open with what the reader already has (the previous
  sentence's point, a known term). Put the new information at the end,
  where the stress falls.
- **One point per paragraph, stated in its first sentence.** Read only the
  first sentences of a section: they should tell its whole argument. If
  they don't, the paragraphs are organised by topic instead of by point.
- **End a paragraph on its point,** not on a summary of itself ("Overall,
  these results highlight..."). The next paragraph's first sentence does
  the linking.
- **Name the noun after "this".** "This drop shows", not "This shows".
- **Links come from logic, not connectors.** If two sentences need
  "Moreover" to sit together, the second probably belongs elsewhere or the
  first is incomplete. "However" is fine when there is a real contrast.
  "Thus" is fine when there is a real inference.

## 5. Rhythm

Generated text runs at one length: 20-28 words, sentence after sentence,
each with two clauses. Human scientific prose varies its length. Use a short
sentence for the main finding ("The error halved."), and longer ones for the
conditions and reasoning around it. Over 40 words, check that the sentence
earns its length. Over 50, it almost never does.

Don't simulate variety by chopping sentences at random. Let the content
decide: a finding is short, a qualification is longer, a method step is as
long as its parameters.

## 6. Terms, numbers, tense, voice

- **One term per concept.** If it is "the classical ensemble" in Results, it
  is not "the traditional model" in the Discussion and "the baseline" in the
  Abstract. Varying terms for elegance makes readers wonder whether two
  things are meant. Keep a short glossary in the working notes and check
  against it.
- **Acronyms**: define at first use in the abstract and again in the body.
  Keep only the ones used at least three times. Never define one in a
  heading.
- **Numbers**: same precision for the same quantity everywhere; uncertainty
  in one format (mean ± SD, with n, or 95% CI) used throughout; units on
  every quantity. Do not report more digits than the uncertainty supports
  (0.83 ± 0.04, not 0.8347 ± 0.0412).
- **Tense**: what you did and found, past ("we trained", "R2 fell");
  established knowledge and what a figure shows, present ("DHFR catalyses",
  "Figure 3 shows").
- **Voice**: active "we" for decisions and actions of the authors. Passive
  is fine when the actor is irrelevant ("compounds were standardised with
  RDKit"). Never use "the authors" for yourselves.
- **Lists**: journals expect prose. Exceptions: the contributions list in a
  conference Introduction, highlights, and steps of an algorithm.

## 7. What generated text looks like, and what to do instead

Editors and reviewers now pattern-match these features. Excess use of
"delve", "underscore", "pivotal", "showcase" and similar words in papers
since 2023 is measurable (Kobak et al. 2025; Liang et al. 2024). Each
feature costs credibility even when the science is sound.

| Feature | Instead |
|---|---|
| Vocabulary in `scripts/lexicon.json` | the measurement, the mechanism, or nothing |
| Generic opener ("In recent years, X has attracted considerable attention") | open with the specific problem and a cited fact about it |
| Three adjectives or three parallel clauses, every time | the one the evidence supports; lists of three only when there really are three |
| "not only X but also Y" | two plain statements |
| Em dash every few sentences | comma, parentheses, or two sentences |
| Every paragraph closes with a summary sentence | end on the point |
| Sentence-initial "Moreover / Furthermore / Additionally / Notably" chains | let the logic link; delete most of them |
| Uniform sentence length and shape | content-driven variety (§5) |
| Hedging stacks ("may potentially") and boosters ("clearly", "remarkably") | one calibrated verb from the claim ladder |
| Self-praise ("our novel, comprehensive framework") | the contrast with named prior work, in numbers |
| Signposting what is about to be said ("In this section, we will discuss...") | say it |
| Colon titles and "Towards..." / "Unlocking..." titles | the finding or the question, plus the system |
| Vague future work ("further studies are needed") | the specific next experiment and what it would decide |

The lint's `review` level means "decide": a word with a real technical
sense (robust regression, statistically significant with its test, energy
landscape, high-leverage points) stays. Keep it and say why in the notes.

## 8. Before and after

The examples show shape only. Every fact in them is a placeholder (`<...>`,
X, Y) and must come from the project. Never copy wording or facts from them
into a manuscript.

**Introduction opener**

> In recent years, machine learning has emerged as a powerful tool that
> has revolutionized drug discovery, offering unprecedented opportunities
> to accelerate the identification of novel therapeutics.

> <Disease> is treated with <drug>, which <specific, cited limitation>
> [cite]. Only <N, from the project data> inhibitors of <target> have
> measured potency [cite], and models trained on so few compounds are easy
> to overrate.

The second version is specific to its paper, carries two sourced facts,
and sets up the gap (small data, overrated models) in its last clause.

**Result**

> Notably, the fingerprint ensemble demonstrated robust and superior
> performance, significantly outperforming the GNN models, which
> underscores the effectiveness of classical approaches.

> The fingerprint ensemble reached R2 = X ± SD over N outer folds, against
> Y ± SD for the best tuned GNN (Holm-adjusted p = P), with every value
> taken from the results files.

**Limitation**

> However, it is important to note that this study has several limitations
> that should be addressed in future work.

> All activities come from <assay type, as stated in the data>, so the
> ranking says nothing about <what that assay cannot measure>. A <specific
> data set or experiment> would show whether the result survives the shift.

**Discussion closer**

> Overall, these findings shed light on the crucial importance of rigorous
> validation and pave the way for future research.

(Delete it. The paragraph's last real sentence was the point.)
