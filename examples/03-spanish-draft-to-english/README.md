# From a Spanish draft to English Results

The authors wrote their Results in Spanish and asked: *"pásalos al inglés para una revista
Q2"* ("put them into English for a Q2 journal"). The skill treats the draft as **content, not
wording**: it keeps every claim, number and citation, writes the English text fresh, and
leaves out what the evidence does not support.

| File | What it is |
|---|---|
| `borrador.md` | the Spanish draft, with the usual generated tics: *cabe destacar*, *juega un papel crucial*, *sientan las bases* |
| `lint_borrador.txt` | real output of the Spanish lint (detected automatically): 4 blocking, 6 review |
| `results_en.md` | the English Results: 58 words, every number from `../study/`, lint clean (`lint_results_en.txt`) |
| `paper_idea.md` | the paper's argument, created with the authors' permission while translating: claims with their evidence, terms with their Spanish form, open questions |
| `informe.md` | the report, in Spanish because that is the language the authors write in: what was left out and why, terms to confirm, the ambiguous passage and the reading chosen |

## What to look at

- **The ambiguous passage.** "el modelo no solo es preciso, sino también fiable" claims
  reliability that no result measures. The skill does not translate it into "reliable":
  it reports the reading it chose and asks the authors to decide (`paper_idea.md`,
  *Preguntas abiertas*).
- **The terms.** "partición por andamiajes" becomes "scaffold split", but whether the
  scaffolds were Bemis–Murcko or generic decides the exact term in Methods. That goes to
  the authors as a question rather than a guess.
- **Only confirmed decisions are recorded.** `paper_idea.md` records one decision, the one
  the authors made (English Results). Everything the skill inferred waits under open
  questions.

*All data in this example are fictitious; see [`../study/`](../study/).*
