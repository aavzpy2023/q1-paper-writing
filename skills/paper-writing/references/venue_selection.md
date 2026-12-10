# Venue selection (assess mode)

Goal: tell the authors which tier the evidence supports today, what would
raise it, and which concrete venues fit. Every venue fact must be checked
in this session. Journal names, quartiles, APCs and scopes from memory are
often wrong or out of date, and a wrong quartile sends the paper to the
wrong place.

## 1. The estimate (from Phase 1)

Take `01_evidence.md`: the estimated tier or range, the binding structural
criterion, and the closable gaps with their cost. Restate them in two or
three lines:

> "Today: <tier> (bound by <criterion and the evidence behind it>). With
> <specific analysis>: <tier>. Closable: <gap> (<cost>), <gap> (<cost>)."

If the user gave a quartile, say whether the evidence supports it.

## 2. Candidate venues (needs web search; skip and say so if unavailable)

1. **Find the category.** Identify the subject categories the paper would
   be indexed under (SJR subject categories; JCR categories if the user has
   access). A paper often fits two, for example Computer Science
   Applications and Drug Discovery, and the same journal can rank
   differently in each.
2. **Build the list.** Find journals that published papers on the same kind
   of problem in the last 2-3 years. Search the topic and look at where
   those papers appeared; this beats browsing a ranking. The project's own
   reference list is a good seed: where do the closest cited works
   publish?
3. **Verify each candidate**, recording source and date:
   - SJR quartile per category (scimagojr.com, public) and the year of the
     ranking. JCR quartile only if the user provides it or it is visible
     on an official page. Otherwise mark it "JCR: not verified".
   - The scope statement, quoted briefly, and whether the paper's main
     claim fits it.
   - Article types and length limits.
   - Open access model and APC, if published.
   - Data and code policy.
   - Typical time to first decision, only if the journal publishes it.
4. **Spread**: 4-6 venues. One or two above the estimate (a reach, worth
   trying if the closable gaps are closed), two or three at the estimate,
   and one below as a safe option. Order them within each group by fit to
   scope, not by impact factor.
5. **Proceedings**: use the CORE (or the field's) rank, the deadline, the
   page limit, and whether the work is better suited to a conference than
   a journal (see `rigor_tiers.md` §7).

Never present a venue that was not found and checked in this session.
Never state a quartile without its source.

## 3. Deliver `02_venues.md`

```markdown
# Venues - <paper> - <date>

## Tier estimate
<2-3 lines from §1>

## Candidates
| Group | Venue | Quartile (index, category, year, source) | Scope fit (quote + why) | Type / limits | OA / APC | Data-code policy | Notes |
|---|---|---|---|---|---|---|---|
| reach | | | | | | | |
| at estimate | | | | | | | |
| safe | | | | | | | |

## What to do before submitting to a reach venue
<closable gaps, each with its cost>

## Caveats
- This is an estimate. Editors and reviewers decide, and a rejection with
  a transfer offer is common.
- For a decision distribution on the manuscript as written, run
  q1-peer-review in `variance N` mode with the chosen venue.
```

Then tell the user, briefly and in their language: the estimate, the top
2-3 candidates and why, and the cheapest step that would raise the tier.
