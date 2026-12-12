# Examples

Three runs of `paper-writing` on one fictitious study. Every lint report, field check and
tracked-changes file here is real output of the skill's scripts; nothing was edited by hand
afterwards.

| Example | Shows |
|---|---|
| [01 · Rewriting a generated Discussion](01-rewrite-discussion/) | 12 blocking lint findings to 0; four content errors a wording fix would miss (a wrong R², an unnamed test, an overclaim the data contradict, an uncited attribution); every number traced to its cell |
| [02 · Word with Zotero citations](02-word-tracked-changes/) | a `.docx` polished as word-level tracked changes, citations and bibliography intact, and a change that would have deleted a citation refused |
| [03 · Spanish draft to English Results](03-spanish-draft-to-english/) | the Spanish lint, Results written fresh in English, `paper_idea.md` created with the terms in both languages, and the report in the authors' language |

<img src="02-word-tracked-changes/preview.png" alt="Tracked changes next to intact Zotero citations in the revised Word file" width="560">

## The case study

[`case-study/`](case-study/) is the other half: a complete, runnable pipeline (data,
five analysis steps, a figure step) and the manuscript whose every number is a macro those
steps wrote. It is what the audit skills are run against. **The data there are simulated.**

## The study

[`study/`](study/) holds the made-up results every example draws on: three CSV files and a
`references.bib` with real papers only. **No result here is real research.**

## Run them yourself

From any example folder:

```bash
python3 ../../skills/paper-writing/scripts/lint_prose.py <file>
python3 ../../skills/paper-writing/scripts/docx_tracked_changes.py manuscript.docx --dump
python3 ../../skills/paper-writing/scripts/check_docx_fields.py manuscript.docx manuscript_revised.docx
```
