# Formats: reading, editing and delivering without breaking the author's tools

The skill writes into whatever the authors use: LaTeX, Markdown (Quarto, R
Markdown), Word, or Google Docs. In each one some objects belong to a tool,
not to the prose: a reference manager's citations, cross-references, caption
numbers, equations, footnotes, comments. They look like text and are not.
Retype one and it still reads right on the page, but the tool has lost it:
the bibliography drops the reference, or the "Table 3" stops updating.
Nobody notices until the proofs.

## Contents
1. The rule for every format
2. Phase 0: detect the format, the citation tool and the delivery
3. LaTeX
4. Markdown, Quarto, R Markdown
5. Word (.docx)
6. Google Docs
7. The change table

## 1. The rule for every format

- **Protected objects are never retyped, reformatted or deleted.** A
  rewrite moves each one whole, together with the claim it supports. If a
  sentence is split, the citation stays with the clause it backs.
- **Removing a citation, cross-reference or footnote is the author's call.**
  In `polish` mode, never. In `write` mode, propose it in the report.
- **New citations go in the way the format's tool expects** (sections 3-6).
  When that is impossible, use `[CITE: Author Year - what it supports]`
  and list it in the report for the author to insert.
- **The author's file is never overwritten** unless it is under git, where
  the diff is the review.

## 2. Phase 0: detect the format, the citation tool and the delivery

Record all three in `00_intake.md`, and state the delivery in one line
before working, so the user knows what will come back:

| Source | Citation tool: how to tell | Delivered as |
|---|---|---|
| `.tex` | `.bib` + `\cite` (BibTeX/biblatex) | edited in place under git, else `<name>_revised.tex` |
| `.md` / `.qmd` / `.Rmd` | `bibliography:` in the YAML header + `[@key]` | edited in place under git, else `<name>_revised.<ext>` |
| `.docx` | field codes, see §5 | `<name>_revised.docx` with tracked changes, or the change table alone |
| Google Docs | links to `zotero.org/google-docs` (Zotero) or `paperpile.com/c/` (Paperpile) | the change table, applied by the author in Suggesting mode |

For Word, `python3 $SKILL_DIR/scripts/check_docx_fields.py paper.docx paper.docx`
prints the inventory of protected objects (citations by manager,
cross-references, captions, equations, notes, comments): run it once at
intake.

## 3. LaTeX

- Protected: every `\cite`-family command and its keys; `\ref`, `\eqref`,
  `\autoref`, `\cref`, `\label`; the project's macros (never replace one with
  its value); math; `%` comments, which are the authors' notes.
- New citation: `\cite{key}` only if `key` is in the project's `.bib`;
  otherwise `[CITE: ...]`. Lint with `--bib` so a missing key is blocking.
- Check: the build (Phase 4, step 6) and `lint_prose.py --bib`.

## 4. Markdown, Quarto, R Markdown

- Protected: `[@key]`, `@key`, `[-@key]`; cross-reference labels
  (`{#fig-x}`, `{#tbl-x}`, `@fig-x`); the YAML header; code chunks and inline
  code (`` `r x` ``), which compute values: keep them, never their output.
- New citation: `[@key]` only if `key` is in the file named by
  `bibliography:`; otherwise `[CITE: ...]`.

## 5. Word (.docx)

**How each tool stores a citation** (inside `word/document.xml`, also in
`footnotes.xml` and `endnotes.xml`):

| Tool | Marker |
|---|---|
| Zotero | field `ADDIN ZOTERO_ITEM CSL_CITATION {...}`; bibliography `ADDIN ZOTERO_BIBL` |
| Mendeley Desktop | field `ADDIN CSL_CITATION {...}` |
| Mendeley Cite | content control (`w:sdt`) tagged `MENDELEY_CITATION...` |
| EndNote | field `ADDIN EN.CITE`, its record in `<w:fldData>`; bibliography `ADDIN EN.REFLIST` |
| Word's own sources | field `CITATION ...`; bibliography `BIBLIOGRAPHY` |
| none (typed by hand) | plain text: "(Lee, 2019)" or "[3]" |

Cross-references are `REF`/`PAGEREF`/`NOTEREF` fields pointing at `_Ref...`
bookmarks; caption numbers are `SEQ` fields; equations are `m:oMath`.

**Reading** is safe with any tool (pandoc, python-docx, unzip). The lint
reads only the visible text and ignores field codes.

**Editing: use the bundled script.** It writes the changes into a copy as
tracked changes and never touches what belongs to the author's tools:

```bash
# 1. See the paragraphs as the script reads them, to copy each 'find' exactly
python3 $SKILL_DIR/scripts/docx_tracked_changes.py paper.docx --dump

# 2. Write <workdir>/changes.json: [{"find": ..., "replace": ..., "paragraph": N, "reason": ...}]
# 3. Apply
python3 $SKILL_DIR/scripts/docx_tracked_changes.py paper.docx <workdir>/changes.json -o paper_revised.docx
```

- Each `find` must be exact and unique, in the document or in `paragraph`
  (the ¶ number from `--dump`, the same one the lint uses).
- The change is applied as a word-level diff, so the reviewer sees only the
  words that changed, as in Word's Compare. The author is "paper-writing",
  so the user can filter these changes in Review → Track Changes.
- A change whose changed words fall inside a citation, field, link, content
  control or someone else's tracked change is refused with the reason. A
  citation inside `find` that stays the same in `replace` is fine. Reword
  around it, or move that change to the change table.
- Nothing is written unless every change applies. The result must also pass
  `check_docx_fields.py`; if it fails, the script deletes the file.
- The script edits the body only. A change in a footnote, endnote or text
  box goes in the change table.

If you edit a `.docx` any other way (a docx skill, your own code), these
rules hold:

1. A field is everything from its `fldChar begin` to its `fldChar end`,
   including the result runs that show "(Lee, 2019)". Edit text only in
   runs outside fields, content controls and math.
2. Never assign `paragraph.text` in python-docx, and never rebuild a
   paragraph from its plain text. Both delete every run, and the fields go
   with them.
3. Keep every namespace prefix and declaration of `document.xml`. A
   serialiser that renames or drops them (plain `xml.etree.ElementTree`)
   breaks `mc:Ignorable` and `mc:Choice Requires`, and Word refuses the file.
   Copy every other part of the package unchanged.
4. Track every change (`w:del` with `w:delText`, `w:ins`), copy each run's
   `w:rPr`, and use ids that are unique in the document.
5. Write `<name>_revised.docx`. Never touch the original.

**Gate, never skipped** (the script runs it itself; run it after any other
method):

```bash
python3 $SKILL_DIR/scripts/check_docx_fields.py <original>.docx <name>_revised.docx --json <workdir>/fields.json
```

Exit 0: every protected object survived. Exit 1: restore what it lists, or
discard the revised file and deliver the change table alone. Never deliver a
`.docx` that failed the gate.

**New citations.** With a reference manager, never type one: a typed
"(Smith, 2020)" looks right and the manager doesn't know it exists. Write
`[CITE: Smith 2020 - what it supports]` and list it, so the author inserts it
with Zotero, Mendeley or EndNote. In a document with typed citations and no
manager, follow its typed style, and only for references already in its
reference list.

## 6. Google Docs

**Reading.** Use the Google Docs connector if the session has one (a tool
that reads a document by its URL). Otherwise, ask the user for an export
(File → Download → Microsoft Word or Markdown) and read that. Either way the
document in Google Docs stays the source.

**Protected:** citations inserted by Zotero or Paperpile, which are links
(the link and its text are one object); the bibliography they generate;
co-authors' comments and suggestions, which are never accepted, rejected or
resolved.

**Delivering.** Use the change table (§7). The author applies each change in
Suggesting mode, so co-authors see it as a suggestion. Connectors write
direct edits, not suggestions: writing into a shared document would remove
that review step and present the changes as the author's own text.

Write directly only when the user explicitly asks, and then:
- in a copy of the document, if the connector can copy files;
- never inside a citation link's text;
- re-read the document afterwards and compare the number of citation links
  before and after. Report the result.

**New citations:** always `[CITE: ...]`, inserted later by the author with
their reference manager.

## 7. The change table

This is the delivery for Google Docs and the fallback for Word. In every other
format it is part of the polish report. One row per change:

| # | Location | Original (exact) | Proposed | Reason |
|---|---|---|---|---|
| 1 | Discussion ¶3 | "...a verbatim, unique quote..." | "...the new wording..." | one line |

- **Location** names the section and paragraph, never a page: pages move.
- **Original** is copied verbatim and long enough to be unique, so the
  author's Find (Ctrl+F) lands on it.
- Citations inside a quoted span are written as they appear, followed by
  `(keep the citation)`, so the author edits around them.
- Proposed corrections of a fact (polish step 3) go at the top, apart from
  wording changes.
