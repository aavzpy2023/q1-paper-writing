# Discussion (and Limitations)

**Purpose**: say what the results mean, how far they reach, and what
readers should now believe or do differently. This is where reviewers
judge whether the authors understand their own evidence.

**Inputs**: the Results as written, the claim-evidence matrix, the
Introduction's stated gap and contribution, prior work with comparable
numbers, prior review findings if any (`peer_review_myself/...`).

## Structure

1. **Principal finding** (1 paragraph): the answer to the question the
   Introduction posed, in one or two sentences, with the one number that
   carries it. Don't re-list the Results.
2. **Interpretation** (1-3 paragraphs): why the result came out this way.
   Give the mechanism or explanation, the alternative explanations, and the
   evidence in this paper that favours or rules out each one. If an
   alternative cannot be ruled out, say so.
3. **Relation to prior work** (1-2 paragraphs): agreement and disagreement,
   with numbers where the settings are comparable, and the likely reason for
   each difference (data, split, metric, leakage).
4. **Limitations** (1-2 paragraphs, or a subsection if the venue wants
   one). For each limitation: what it is, which claim it qualifies, in which
   direction it could bias the result, and what would resolve it. State it
   plainly, without apology. A limitation tied to its claim reads as
   command of the evidence; a defensive list reads as weakness.
5. **Implications** (1 paragraph): what practitioners or researchers
   should do differently. Name specific next experiments, not "further
   studies are needed".

## Tier deltas

- **Q1**: alternative explanations are weighed explicitly; comparison with
  named prior values; implications framed for the journal's category; every
  limitation tied to the claim it limits.
- **Q2**: comparison with prior work; limitations with consequences.
- **Q3-Q4**: interpretation and limitations; a shorter comparison.

The claim ladder (`style.md` §3) applies most strictly here, because this
is where overreach happens: implications that go beyond the tested scope,
mechanism stated as fact when it was not tested.

## Failure modes

- Restating Results with adjectives.
- New results first appearing in the Discussion. Move them to Results.
- Limitations confined to a final paragraph while the claims they qualify
  are stated without qualification earlier.
- Overreach in implications (clinical, industrial) beyond what was tested.
- Generic future work.
- A closing summary paragraph that repeats the abstract (that's the
  Conclusions' job, if the venue has one).
