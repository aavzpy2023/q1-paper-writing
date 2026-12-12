<div align="center">

# 📄 Q1 Paper Skills

### Agent skills for preparing a scientific paper: write it, draw its figures, audit the code behind it, review it like a Q1 referee.

![License](https://img.shields.io/badge/license-MIT-yellow)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/deps-stdlib%20%C2%B7%20matplotlib%20for%20figures-brightgreen)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20more-blueviolet)

</div>

---

## The four skills

| Skill | What it does | Get it |
|---|---|---|
| ✍️ **`paper-writing`** | Writes, rewrites or polishes any section of a paper at Q1 standard, calibrated to the target quartile. Keeps numbers and citations traceable and removes LLM-sounding prose. | **Free, in this repo** |
| 📊 **`paper-figures`** | Plots a figure from your results files: the form the data support, uncertainty with its definition, journal column width and embedded fonts, a colour-vision-safe palette, and a provenance record that ties every value to the file that produced it. | **Free, in this repo** |
| 🔬 **`science-code-audit`** | Audits the code behind a paper like a reproducibility editor: data leakage, split design, nested CV, metric definitions, independent recomputation of the headline numbers, CODECHECK-style reruns. | Agensi *(link coming)* |
| 🧑‍⚖️ **`q1-peer-review`** | Simulates a Q1 peer review: a blind, role-separated reviewer panel, a refute-biased verifier that drops false alarms, and an editor decision with a revision roadmap. | Agensi *(link coming)* |

They are designed as one workflow:

```mermaid
flowchart LR
    F["📊 paper-figures<br/>plot the results<br/>uncertainty · provenance"] --> W["✍️ paper-writing<br/>draft and polish"]
    W --> A["🔬 science-code-audit<br/>is the code right?<br/>do the numbers recompute?"]
    A --> R["🧑‍⚖️ q1-peer-review<br/>what would a Q1 referee say?"]
    R -->|revision roadmap| W
    R -->|figure findings| F
```

Each skill works on its own; when the others are installed they hand results to each other
(an audit's findings become evidence for the reproducibility reviewer, for example).

---

## ✍️ paper-writing

**Prose is always Q1. Claims always follow the evidence.** The quartile you target (Q1–Q4, or
CORE A*–C for conferences) changes what the paper is expected to contain and what counts as a
gap. It never lowers the writing, and it never inflates a claim.

- **Every section**: title, abstract, introduction, methods, results, discussion, conclusions,
  captions, declarations, cover letter, or the whole manuscript.
- **Your format, your reference manager**: Word, Google Docs, Markdown/Quarto or LaTeX, with
  results from CSV or Excel. Citations inserted by Zotero, Mendeley, EndNote or Paperpile are
  never retyped, so your bibliography keeps working (see the table below).
- **Write in your language, publish in English**: give it your draft in Spanish (or any
  language) and it writes the English paper from it: written fresh rather than translated
  sentence by sentence, with a glossary of the technical terms for you to confirm. The
  claims, story and confirmed terms go into `paper_idea.md` (with your permission), so every
  later section uses the same English terms.
- **Nothing invented.** A missing value, citation or name becomes a visible placeholder
  (`[VALUE: …]`, `[CITE: …]`) instead of something plausible.
- **Minimal edits when you have already revised**: polish mode changes only what needs it, so
  the diff stays reviewable.
- **Remembers the paper between sessions**: `paper_idea.md` keeps the question, contribution,
  claims with their evidence, target venue and the decisions taken, and the skill updates it
  only with what you decided or confirmed.
- **Assess mode**: which quartile can this evidence realistically target, which gaps would
  raise it, and 4–6 candidate journals with sourced quartiles.
- **A prose linter in English and Spanish.** The English list follows measured excess
  vocabulary in post-2023 papers (Kobak et al., 2025; Liang et al., 2024). The Spanish list
  ("cabe destacar", "juega un papel crucial", "en este sentido", "arroja luz sobre"…) is a
  style judgement, since no equivalent study exists yet. Other languages get the checks that
  don't depend on vocabulary:

```text
$ python3 scripts/lint_prose.py demo.md

BLOCKING (5)
  demo.md:1  [delve] "delve" - Say what was done: examined, measured, compared, tested.
  demo.md:1  [showcase] "showcases" - show, report, or just state the result.
  demo.md:1  [underscore] "underscores" - State the consequence; 'this underscores' adds nothing.
  demo.md:1  [pivotal] "pivotal" - Say what depends on it and how much.
  demo.md:1  [crucial] "crucial" - Say why: what fails without it. Do not swap in 'critical' or 'essential'.

REVIEW (5)
  demo.md:1  [robust] "robust" - Say what was varied and how little the result moved (e.g. 'R2 varied
             by 0.02 across seeds'). Keep only the technical sense (robust regression, robust standard errors).
  demo.md:1  [state-of-the-art] "state-of-the-art" - Name the method, the benchmark and the citation.
  ...
```

The linter is a style rule, not an AI detector, and the skill never presents it as one.

### How your changes come back

| You write in | You get back | Citations |
|---|---|---|
| **Word** | `paper_revised.docx` with word-level tracked changes (author "paper-writing"), written by the bundled `docx_tracked_changes.py`: no other tool needed, your file untouched | Zotero, Mendeley and EndNote fields are never edited; a change that would touch one is refused, and `check_docx_fields.py` blocks delivery if anything was lost |
| **Google Docs** | a change table (exact original, proposal, reason) to apply in Suggesting mode, so co-authors see suggestions | Zotero and Paperpile links are never edited |
| **LaTeX / Markdown** under git | edits in place: the diff is the review | `\cite{}` / `[@key]` only with keys in your `.bib` |

New citations the text needs are marked `[CITE: Author Year - what it supports]`, for you to
insert with your reference manager. The skill never types one in.

Talk to it in your language: *"escribe la discusión"*, *"que no suene a IA"*, *"pásalo al
inglés"*, *"¿a qué cuartil lo mando?"*. Notes and reports come back in your language; the
manuscript is written in the journal's.

---

## 📊 paper-figures

**A figure is a claim.** It is held to the standard of the sentence that cites it: it shows what
the data support, it says how uncertain that is, and every value in it traces back to the file
that produced it. Most rejected figures are not ugly — they are overstated, or they hide the
uncertainty, or nobody can tell where their numbers came from.

What it does, from a results file to a submittable figure:

| | |
|---|---|
| **Picks the form the data ask for** | Amount, distribution, proportion, x–y, time course or uncertainty itself — then whether the data are *paired*, which is the fault this skill catches most often: a paired test under a figure of two independent-looking bars. |
| **Refuses to hide uncertainty** | Standard deviation, standard error and confidence interval are three different bar lengths for the same data, so the caption names which one and at what level. A claimed difference is drawn *as a difference with its interval*, because overlapping bars are not a test. |
| **Draws at the journal's width** | 85/120/180 mm or the venue's own numbers, so nothing is scaled afterwards and no 7 pt label silently becomes 3.5 pt. Vector PDF, TrueType embedded, never a JPEG plot. |
| **Keeps the colour honest** | Okabe–Ito by default, every pair checked under protanopia, deuteranopia, tritanopia and grayscale; rainbow colormaps rejected. Each series encoded twice, colour plus marker or dash. |
| **Records provenance** | `paper_style.save()` writes a `.prov.json` beside the figure: script, input files with their SHA-256, row selection, seed, git commit. If the data changed since the figure was drawn, the lint says the figure is stale. |
| **Covers software papers** | Interface screenshots and architecture diagrams have their own rules: text still legible in print, nothing private in the frame, every arrow defined and found in the code, and no usability claim resting on a screenshot. |

```bash
python3 skills/paper-figures/scripts/lint_figure.py fig03.pdf \
    --width single --venue elsevier --caption caption.txt --require-provenance
```

The lint reads the figure file itself — physical size from the PDF, colours from its content
streams, dpi from the PNG header — and checks the caption for the things reviewers ask about:
error bars defined with a level, *n* stated, significance marks backed by a named test, panel
letters contiguous. Standard library only, so it runs wherever the paper does.

It hands the caption to `paper-writing`, which lints its prose and ties it to the
claim–evidence matrix. Figure-making and manuscript prose stay separate skills on purpose: the
moment you want a figure drawn is usually mid-analysis, not mid-writing.

---

## 🔎 See it work

[`examples/`](examples/) has three real runs on a fictitious study, with every lint report and
output file the scripts produced:

- **[A generated Discussion, rewritten](examples/01-rewrite-discussion/)**: 12 blocking lint
  findings down to 0, plus four content errors a wording fix would miss (a wrong R², an unnamed
  test, an overclaim the data contradict, an uncited attribution).
- **[A Word file with Zotero citations](examples/02-word-tracked-changes/)**: polished as
  tracked changes, citations intact, and a change that would have deleted one refused.
- **[A Spanish draft, written up in English](examples/03-spanish-draft-to-english/)**: the
  Spanish lint, the English Results, and `paper_idea.md` with the terms in both languages.

<img src="examples/02-word-tracked-changes/preview.png" alt="Tracked changes next to intact Zotero citations" width="520">

---

## 🧩 Works well with paper-template

**[paper-template](https://github.com/aavzpy2023/paper_template)** is a free LaTeX template
where no number is typed by hand: each analysis script writes its results as macros, and a check
fails the build if the text names one that no script produced. The same manuscript builds as a
reading copy and as Springer or Elsevier layouts.

`paper-writing` follows the same rule. In a project like this it cites the macro instead of typing
the value, and `lint_prose.py --numbers` flags any decimal or percentage typed by hand.

The template makes sure the numbers are right. The skill makes sure the prose around them is.

---

## Install

**Claude Code (plugin):**

```text
/plugin marketplace add aavzpy2023/q1-paper-writing
/plugin install q1-paper@aavzpy2023-research
```

**Claude Code (manual), Codex CLI, Cursor, Gemini CLI and other agents that read `SKILL.md`:**
copy the skill folders into your agent's skills folder, for example:

```bash
git clone https://github.com/aavzpy2023/q1-paper-writing
cp -r q1-paper-writing/skills/paper-writing ~/.claude/skills/
cp -r q1-paper-writing/skills/paper-figures ~/.claude/skills/
```

The scripts need Python 3.10+ and nothing else, except `paper_style.py`, the matplotlib house
style for figures. Every lint, including `lint_figure.py`, is standard library only.

Then just ask: *"rewrite the discussion for a Q1 journal"*, *"polish this abstract, it sounds
like ChatGPT"*, *"which quartile can I send this to?"*.

> **Claude Code gets the most out of these skills** (questions with options, parallel
> subagents for the review panel). Other agents run the same workflow sequentially.

---

## Where the rules come from

Every rule is traceable to published guidance: Gopen & Swan (1990) on reader expectations,
Swales' CARS model for introductions, Mensh & Kording (2017), REFORMS, DOME and TRIPOD+AI for
ML methods reporting, Lakens (2017) on equivalence claims, and the excess-vocabulary studies
above. See [`skills/paper-writing/references/sources.md`](skills/paper-writing/references/sources.md).

The figure criteria restate, in this repo's own words and adapted to matplotlib and to journal
production, principles set out in Claus O. Wilke's *Fundamentals of Data Visualization*
(O'Reilly, 2019; [full manuscript](https://clauswilke.com/dataviz/), CC BY-NC-ND 4.0). No text,
figure or code from that book is reproduced here.

## Contributing

Issues and pull requests are welcome, especially new entries for the prose lexicon with a
reason and a better alternative. Run the tests with:

```bash
python -m pytest -q skills/paper-writing/scripts/tests skills/paper-figures/scripts/tests
```

## License

`paper-writing` and `paper-figures` are [MIT](LICENSE). `science-code-audit` and
`q1-peer-review` are sold separately under their own licenses.

---

<div align="center">

**¿Hablas español?** Las skills entienden pedidos en español y responden en tu idioma.
Escribe tu borrador en español y `paper-writing` redacta el paper en inglés; o pule tu texto en
español con su linter propio.

</div>
