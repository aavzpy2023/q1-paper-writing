# Polishing a Word manuscript with Zotero citations

The authors revised their Discussion by hand in Word, citing with Zotero, and asked for the
wording to be polished. This is `polish` mode: the smallest change that reads at Q1 level,
delivered as tracked changes they can accept or reject one by one.

<img src="preview.png" alt="The revised Discussion in LibreOffice, showing tracked deletions and insertions next to intact Zotero citations" width="640">

<sub>`manuscript_revised.docx` opened in LibreOffice. The Zotero citations and the bibliography
were never touched.</sub>

## Files

| File | What it is |
|---|---|
| `manuscript.docx` | the authors' file: three `ADDIN ZOTERO_ITEM` citation fields and a Zotero bibliography spanning three paragraphs. Never modified. |
| `changes.json` | the four wording changes, each with its reason |
| `manuscript_revised.docx` | the copy with word-level tracked changes by "paper-writing" |
| `apply_output.txt` | what `docx_tracked_changes.py` printed |
| `fields_check.txt` | `check_docx_fields.py`: 3 citations and 1 bibliography before and after |
| `refused_change.json`, `refused_output.txt` | a change that would have deleted the ESOL citation. The script refused it and wrote nothing. |

## Commands

```bash
S=../../skills/paper-writing/scripts
python3 $S/docx_tracked_changes.py manuscript.docx --dump              # paragraphs, numbered as the lint numbers them
python3 $S/docx_tracked_changes.py manuscript.docx changes.json -o manuscript_revised.docx
python3 $S/check_docx_fields.py manuscript.docx manuscript_revised.docx
```

## What the changes do

| ¶ | Original | Revised | Reason |
|---|---|---|---|
| 2 | clearly outperformed | outperformed | booster: the numbers and the test carry it |
| 2 | Notably, both models | Both models | empty connector |
| 2 | which underscores that the gap comes from … | so the gap is consistent with …, which were not tested directly | claim ladder: one data set and no test of the mechanism |
| 3 | Furthermore, it is important to note that the model | The model | empty frame and connector |

Every number stays as the authors wrote it, and every citation stays where it was.

*All data in this example are fictitious; see [`../study/`](../study/).*
