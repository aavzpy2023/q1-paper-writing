#!/usr/bin/env python3
"""Check that an edited .docx kept every object the author's tools own.

Usage: check_docx_fields.py ORIGINAL.docx REVISED.docx [--json OUT.json]

Reference managers (Zotero, Mendeley, EndNote) store each citation as a Word
field or content control whose code holds the item data; the visible
"(Smith, 2020)" is only its last rendering. An edit that retypes that text, or
rewrites a paragraph wholesale (python-docx's `paragraph.text = ...` does),
leaves the same words on the page and a citation the manager no longer knows,
so the bibliography silently drops it. Cross-references, caption numbers,
equations, footnotes and comments break the same way.

Compares both files object by object (by type and full field code) across the
body, footnotes and endnotes. Exit 0 when the revised file holds exactly the
original's protected objects, 1 when any is missing, altered or added, 2 on
unreadable input. A field deleted under tracked changes counts as missing:
removing a citation is the author's call, not a wording change.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
PARTS = ("word/document.xml", "word/footnotes.xml", "word/endnotes.xml")

# Order matters: the first matching prefix of the upper-cased field code wins.
FIELD_KINDS = (
    ("ADDIN ZOTERO_ITEM", "zotero-citation"),
    ("ADDIN ZOTERO_BIBL", "zotero-bibliography"),
    ("ADDIN CSL_CITATION", "mendeley-citation"),
    ("ADDIN MENDELEY BIBLIOGRAPHY", "mendeley-bibliography"),
    ("ADDIN MENDELEY", "mendeley-citation"),
    ("ADDIN EN.CITE.DATA", "endnote-citation-data"),
    ("ADDIN EN.CITE", "endnote-citation"),
    ("ADDIN EN.REFLIST", "endnote-bibliography"),
    ("REF ", "cross-reference"),
    ("PAGEREF ", "cross-reference"),
    ("NOTEREF ", "cross-reference"),
    ("SEQ ", "caption-number"),
    ("CITATION ", "word-citation"),
    ("BIBLIOGRAPHY", "word-bibliography"),
)


def field_kind(code: str) -> str:
    upper = code.strip().upper()
    for prefix, kind in FIELD_KINDS:
        if upper.startswith(prefix):
            return kind
    return "other-field"


def _norm(code: str) -> str:
    return " ".join(code.split())


def inventory(path: Path) -> Counter:
    """(kind, identity) -> count for every protected object in the file."""
    found: Counter = Counter()
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        if PARTS[0] not in names:
            raise ValueError(f"{path}: not a Word document (no {PARTS[0]})")
        for part in PARTS:
            if part in names:
                _scan(ET.fromstring(z.read(part)), part, found)
    return found


def _scan(root: ET.Element, part: str, found: Counter) -> None:
    # One (code parts, data) per open complex field; fields nest. EndNote keeps each citation's record in
    # <w:fldData> rather than in the code, so the data is part of the field's identity.
    stack: list[tuple[list[str], str]] = []
    for el in root.iter():
        tag = el.tag
        if tag == W + "fldChar":
            kind = el.get(W + "fldCharType")
            if kind == "begin":
                data = el.find(W + "fldData")
                stack.append(([], "".join((data.text or "").split()) if data is not None else ""))
            elif kind == "end" and stack:
                parts, data = stack.pop()
                code = _norm("".join(parts))
                if code:
                    found[(field_kind(code), f"{code} [data:{data}]" if data else code)] += 1
        elif tag == W + "instrText" and stack:
            stack[-1][0].append(el.text or "")
        elif tag == W + "fldSimple":
            code = _norm(el.get(W + "instr", ""))
            found[(field_kind(code), code)] += 1
        elif tag == W + "sdt":
            pr = el.find(W + "sdtPr")
            label = ""
            if pr is not None:
                for child in (W + "tag", W + "alias"):
                    node = pr.find(child)
                    if node is not None and node.get(W + "val"):
                        label = node.get(W + "val")
                        break
            kind = "mendeley-citation" if "MENDELEY" in label.upper() else "content-control"
            found[(kind, label)] += 1
        elif tag == M + "oMath":
            found[("equation", _norm("".join(t.text or "" for t in el.iter(M + "t"))))] += 1
        elif tag in (W + "footnoteReference", W + "endnoteReference"):
            found[("note-reference", el.get(W + "id", ""))] += 1
        elif tag == W + "commentRangeStart" and part == PARTS[0]:
            found[("comment", el.get(W + "id", ""))] += 1
        elif tag == W + "bookmarkStart" and (el.get(W + "name") or "").startswith("_Ref"):
            found[("cross-reference-target", el.get(W + "name"))] += 1


def compare(original: Counter, revised: Counter) -> dict:
    missing = original - revised
    added = revised - original
    kinds = sorted({k for k, _ in original} | {k for k, _ in revised})
    summary = {
        k: {
            "original": sum(n for (kk, _), n in original.items() if kk == k),
            "revised": sum(n for (kk, _), n in revised.items() if kk == k),
        }
        for k in kinds
    }
    return {
        "ok": not missing and not added,
        "summary": summary,
        "missing_or_altered": [{"kind": k, "code": c, "count": n} for (k, c), n in sorted(missing.items())],
        "added": [{"kind": k, "code": c, "count": n} for (k, c), n in sorted(added.items())],
    }


def _readable(code: str) -> str:
    """EndNote's base64 record -> 'ADDIN EN.CITE (Author Year)'; other codes are shortened."""
    m = re.search(r" \[data:([A-Za-z0-9+/=]+)\]$", code)
    if m:
        try:
            record = base64.b64decode(m.group(1)).decode("utf-8", "replace")
        except (binascii.Error, ValueError):
            record = ""
        found = [x.group(1) for x in (re.search(r"<Author>([^<]*)</Author>", record),
                                      re.search(r"<Year>([^<]*)</Year>", record)) if x]
        code = code[:m.start()] + (f" ({' '.join(found)})" if found else "")
    return code if len(code) <= 100 else code[:97] + "..."


def format_result(result: dict) -> str:
    lines = [f"{'object':<26}{'original':>9}{'revised':>9}"]
    for kind, counts in result["summary"].items():
        flag = "" if counts["original"] == counts["revised"] else "   <-- differs"
        lines.append(f"{kind:<26}{counts['original']:>9}{counts['revised']:>9}{flag}")
    for title, key in (("MISSING OR ALTERED", "missing_or_altered"), ("ADDED", "added")):
        if result[key]:
            lines.append(f"\n{title} ({sum(i['count'] for i in result[key])})")
            for item in result[key]:
                code = _readable(item["code"])
                lines.append(f"  {item['kind']}: {code}" + (f"  x{item['count']}" if item["count"] > 1 else ""))
    lines.append("\nOK: every protected object survived." if result["ok"]
                 else "\nFAIL: restore these objects, or deliver a change table instead of the edited file.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("original", type=Path)
    ap.add_argument("revised", type=Path)
    ap.add_argument("--json", type=Path, help="also write the result as JSON")
    args = ap.parse_args(argv)
    try:
        result = compare(inventory(args.original), inventory(args.revised))
    except (OSError, zipfile.BadZipFile, ET.ParseError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(format_result(result))
    if args.json:
        args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
