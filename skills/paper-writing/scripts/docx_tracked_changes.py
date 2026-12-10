#!/usr/bin/env python3
"""Apply wording changes to a copy of a .docx as tracked changes, without touching the author's tools.

Usage:
    docx_tracked_changes.py ORIGINAL.docx --dump
    docx_tracked_changes.py ORIGINAL.docx CHANGES.json -o REVISED.docx [--author NAME] [--date ISO]

--dump prints each body paragraph as this script sees it ("¶N: text"), with the
numbering lint_prose.py uses, so every 'find' can be copied exactly.

CHANGES.json is a list of {"find": ..., "replace": ..., "paragraph": N (optional),
"reason": ... (optional)}. 'find' must occur exactly once in the document (or in
paragraph N). Each change is applied as a word-level diff, so a reviewer sees
only the words that changed, as in Word's own Compare.

Only plain text runs are edited. Fields (Zotero, Mendeley, EndNote citations,
cross-references, captions), content controls, hyperlinks (Zotero or Paperpile
citations from Google Docs), math, notes and other people's tracked changes are
protected: a change whose changed words fall inside one is refused, with the
reason. Nothing is written unless every change can be applied, and the result
must pass check_docx_fields.py, or it is deleted.

Exit 0 on success, 1 when a change was refused or the field check failed,
2 on bad input. Standard library only.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import difflib
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docx_fields  # noqa: E402

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = "{%s}" % W_NS
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
DOC = "word/document.xml"

# Containers whose runs are visible text that belongs to someone else's tool or edit.
PROTECTED_CONTAINERS = {W + t for t in ("hyperlink", "sdt", "fldSimple", "ins", "moveTo", "smartTag", "customXml")}
# Containers whose text is not visible (pending deletions).
HIDDEN_CONTAINERS = {W + t for t in ("del", "moveFrom")}
EDITABLE_RUN_CHILDREN = {W + "rPr", W + "t", W + "lastRenderedPageBreak"}
TRACK_TAGS = {W + t for t in ("ins", "del", "moveFrom", "moveTo", "comment", "commentRangeStart",
                              "commentRangeEnd", "commentReference", "rPrChange", "pPrChange")}


class ChangeError(Exception):
    pass


@dataclass
class Piece:
    """A run's contribution to a paragraph's visible text."""
    run: ET.Element
    start: int
    text: str
    editable: bool


# Parsing and serialising without breaking the package

def read_package(path: Path) -> tuple[list[zipfile.ZipInfo], dict[str, bytes]]:
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        return infos, {i.filename: z.read(i.filename) for i in infos}


def parse_document(xml: bytes) -> ET.Element:
    # ElementTree drops namespace declarations it doesn't use and invents prefixes for unknown
    # ones; Word then refuses the file (mc:Ignorable names prefixes that must stay declared).
    # Registering every prefix keeps the names, and serialise() restores the original root tag.
    # Inner elements declare namespaces too (mc:Choice Requires="wps" names one by its prefix).
    for prefix, uri in dict(re.findall(r'xmlns:(\w+)="([^"]+)"', xml.decode("utf-8"))).items():
        if not re.fullmatch(r"ns\d+", prefix):
            ET.register_namespace(prefix, uri)
    return ET.fromstring(xml)


def serialise(root: ET.Element, original: bytes) -> bytes:
    out = ET.tostring(root, encoding="unicode")
    src = original.decode("utf-8")
    decl = re.match(r"<\?xml[^>]*\?>", src)
    orig_root = re.search(r"<w:document\b[^>]*>", src)
    new_root = re.match(r"<w:document\b[^>]*>", out)
    if not (orig_root and new_root):
        raise ChangeError("unexpected document root; refusing to write")
    # ElementTree hoists to the root the namespaces the original declared on inner elements; keep those too.
    declared = set(re.findall(r'xmlns:(\w+)=', orig_root.group(0)))
    extra = "".join(f' xmlns:{p}="{u}"' for p, u in re.findall(r'xmlns:(\w+)="([^"]+)"', new_root.group(0))
                    if p not in declared)
    out = orig_root.group(0)[:-1] + extra + ">" + out[new_root.end():]
    return ((decl.group(0) + "\r\n") if decl else "").encode("utf-8") + out.encode("utf-8")


def write_package(path: Path, infos: list[zipfile.ZipInfo], parts: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w") as z:
        for info in infos:
            z.writestr(info, parts[info.filename], compress_type=info.compress_type)


# Reading paragraphs as text, run by run

def _run_text(run: ET.Element) -> str:
    parts = []
    for child in run:
        if child.tag == W + "t":
            parts.append(child.text or "")
        elif child.tag == W + "tab":
            parts.append("\t")
        elif child.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts)


class Paragraphs:
    """Every body paragraph with the field depth it starts at (complex fields can span paragraphs)."""

    def __init__(self, root: ET.Element):
        self.root = root
        self.parents = {child: parent for parent in root.iter() for child in parent}
        self.items: list[tuple[ET.Element, int]] = []
        depth = 0
        for p in root.iter(W + "p"):
            self.items.append((p, depth))
            depth = self._walk(p, depth, None)

    def pieces(self, index: int) -> list[Piece]:
        p, depth = self.items[index]
        out: list[Piece] = []
        self._walk(p, depth, out)
        return out

    def _walk(self, p: ET.Element, depth: int, out: list[Piece] | None) -> int:
        pos = 0

        def visit(el: ET.Element, protected: bool, hidden: bool) -> None:
            nonlocal depth, pos
            for child in el:
                tag = child.tag
                if tag == W + "p":
                    continue  # a paragraph nested in a text box is listed on its own
                if tag == W + "r":
                    has_field = False
                    for fc in child.iter(W + "fldChar"):
                        has_field = True
                        kind = fc.get(W + "fldCharType")
                        if kind == "begin":
                            depth += 1
                        elif kind == "end":
                            depth = max(depth - 1, 0)
                    if hidden:
                        continue
                    text = _run_text(child)
                    editable = (not protected and not has_field and depth == 0 and el is p
                                and all(c.tag in EDITABLE_RUN_CHILDREN for c in child))
                    if text and out is not None:
                        out.append(Piece(child, pos, text, editable))
                    pos += len(text)
                elif tag in HIDDEN_CONTAINERS:
                    visit(child, protected, True)
                elif tag in PROTECTED_CONTAINERS:
                    visit(child, True, hidden)
                elif tag.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/math}"):
                    continue  # equations: not text this script edits, and lint ignores them too
                else:
                    visit(child, protected, hidden)

        visit(p, False, False)
        return depth

    def text(self, index: int) -> str:
        return "".join(pc.text for pc in self.pieces(index))


# Locating and planning changes

_TOKEN = re.compile(r"\w+|\s+|[^\w\s]")


def diff_ops(old: str, new: str) -> list[tuple[int, int, str]]:
    """(start, end, replacement) in `old` coordinates, word by word."""
    a, b = _TOKEN.findall(old), _TOKEN.findall(new)
    offs = [0]
    for tok in a:
        offs.append(offs[-1] + len(tok))
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            ops.append((offs[i1], offs[i2], "".join(b[j1:j2])))
    return ops


def locate(paras: Paragraphs, change: dict, texts: list[str]) -> tuple[int, int]:
    find = change.get("find")
    if not isinstance(find, str) or not find or not isinstance(change.get("replace"), str):
        raise ChangeError("each change needs a non-empty 'find' and a 'replace' string")
    wanted = change.get("paragraph")
    candidates = [wanted - 1] if isinstance(wanted, int) else range(len(texts))
    hits = []
    for i in candidates:
        if not 0 <= i < len(texts):
            raise ChangeError(f"paragraph {wanted} does not exist (the document has {len(texts)})")
        start = texts[i].find(find)
        while start != -1:
            hits.append((i, start))
            start = texts[i].find(find, start + 1)
    if not hits:
        raise ChangeError("'find' text not found; copy it from --dump")
    if len(hits) > 1:
        where = ", ".join(f"¶{i + 1}" for i, _ in hits[:5])
        raise ChangeError(f"'find' text occurs {len(hits)} times ({where}); make it longer or give 'paragraph'")
    return hits[0]


def _covering(pieces: list[Piece], pos: int) -> Piece | None:
    for pc in pieces:
        if pc.start <= pos < pc.start + len(pc.text):
            return pc
    return None


def check_op(pieces: list[Piece], start: int, end: int) -> None:
    for pos in range(start, end):
        pc = _covering(pieces, pos)
        if pc is None or not pc.editable:
            raise ChangeError("the changed words include a citation, field, link or tracked change; "
                              "reword around it, or deliver this change in the change table")
    if start == end and not _anchor(pieces, start):
        raise ChangeError("the insertion point sits inside a citation, field or link")


def _anchor(pieces: list[Piece], pos: int) -> tuple[Piece, bool] | None:
    """Editable run to insert next to: (piece, insert_after)."""
    left = _covering(pieces, pos - 1) if pos > 0 else None
    if left is not None and left.editable:
        return left, True
    right = _covering(pieces, pos)
    if right is not None and right.editable:
        return right, False
    return None


# Applying one replacement

class Editor:
    def __init__(self, paras: Paragraphs, author: str, date: str):
        self.paras = paras
        self.author = author
        self.date = date
        ids = [int(v) for el in paras.root.iter() if el.tag in TRACK_TAGS
               for v in [el.get(W + "id")] if v and v.lstrip("-").isdigit()]
        self.next_id = max(ids, default=0) + 1

    def _mark(self, tag: str) -> ET.Element:
        el = ET.Element(W + tag, {W + "id": str(self.next_id), W + "author": self.author, W + "date": self.date})
        self.next_id += 1
        return el

    def _split(self, p: ET.Element, run: ET.Element, text: str, cut: int) -> tuple[ET.Element, ET.Element]:
        """Split an editable run at `cut` characters; returns (left, right), both in the paragraph."""
        left, right = _clone_with_text(run, text[:cut]), _clone_with_text(run, text[cut:])
        i = list(p).index(run)
        p.remove(run)
        p.insert(i, right)
        p.insert(i, left)
        return left, right

    def apply(self, index: int, start: int, end: int, new: str) -> None:
        p = self.paras.items[index][0]
        pieces = self.paras.pieces(index)
        deleted: list[ET.Element] = []
        if end > start:
            for pc in [pc for pc in pieces if pc.start < end and pc.start + len(pc.text) > start]:
                run, text, lo = pc.run, pc.text, pc.start
                a, b = max(start - lo, 0), min(end - lo, len(text))
                if b < len(text):
                    run, _ = self._split(p, run, text, b)
                    text = text[:b]
                if a > 0:
                    _, run = self._split(p, run, text, a)
                deleted.append(run)
        ins_rpr = None
        if deleted:
            first = list(p).index(deleted[0])
            wrapper = self._mark("del")
            for run in deleted:
                p.remove(run)
                for t in run.findall(W + "t"):
                    t.tag = W + "delText"
                wrapper.append(run)
            p.insert(first, wrapper)
            at = first + 1
            ins_rpr = deleted[0].find(W + "rPr")
        else:
            piece, after = _anchor(pieces, start)
            run, text, lo = piece.run, piece.text, piece.start
            cut = start - lo
            if 0 < cut < len(text):
                left, _ = self._split(p, run, text, cut)
                at = list(p).index(left) + 1
            else:
                at = list(p).index(run) + (1 if after else 0)
            ins_rpr = run.find(W + "rPr")
        if new:
            ins = self._mark("ins")
            r = ET.SubElement(ins, W + "r")
            if ins_rpr is not None:
                r.append(copy.deepcopy(ins_rpr))
            t = ET.SubElement(r, W + "t", {XML_SPACE: "preserve"})
            t.text = new
            p.insert(at, ins)


def _clone_with_text(run: ET.Element, text: str) -> ET.Element:
    new = ET.Element(run.tag, dict(run.attrib))
    rpr = run.find(W + "rPr")
    if rpr is not None:
        new.append(copy.deepcopy(rpr))
    t = ET.SubElement(new, W + "t", {XML_SPACE: "preserve"})
    t.text = text
    return new


# Driver

def plan(paras: Paragraphs, changes: list[dict]) -> tuple[list[tuple[int, int, int, str]], list[str]]:
    texts = [paras.text(i) for i in range(len(paras.items))]
    ops, errors, spans = [], [], []
    for n, change in enumerate(changes, 1):
        try:
            index, at = locate(paras, change, texts)
            end = at + len(change["find"])
            if any(i == index and at < e and s < end for i, s, e in spans):
                raise ChangeError("overlaps an earlier change in the list")
            spans.append((index, at, end))
            pieces = paras.pieces(index)
            for s, e, new in diff_ops(change["find"], change["replace"]):
                check_op(pieces, at + s, at + e)
                ops.append((index, at + s, at + e, new))
        except ChangeError as exc:
            errors.append(f"change {n}: {exc}")
    return ops, errors


def apply_changes(original: Path, changes: list[dict], output: Path, author: str, date: str) -> list[str]:
    infos, parts = read_package(original)
    if DOC not in parts:
        raise ChangeError(f"{original}: not a Word document")
    root = parse_document(parts[DOC])
    paras = Paragraphs(root)
    ops, errors = plan(paras, changes)
    if errors:
        return errors
    editor = Editor(paras, author, date)
    for index, start, end, new in sorted(ops, key=lambda o: (o[0], o[1]), reverse=True):
        editor.apply(index, start, end, new)
    parts[DOC] = serialise(root, parts[DOC])
    write_package(output, infos, parts)
    result = check_docx_fields.compare(check_docx_fields.inventory(original), check_docx_fields.inventory(output))
    if not result["ok"]:
        output.unlink()
        return ["field check failed after writing; nothing delivered:\n" + check_docx_fields.format_result(result)]
    return []


def dump(path: Path) -> str:
    _, parts = read_package(path)
    paras = Paragraphs(parse_document(parts[DOC]))
    return "\n".join(f"¶{i + 1}: {paras.text(i)}" for i in range(len(paras.items)) if paras.text(i).strip())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("original", type=Path)
    ap.add_argument("changes", type=Path, nargs="?")
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--dump", action="store_true", help="print the paragraphs as this script reads them")
    ap.add_argument("--author", default="paper-writing")
    ap.add_argument("--date", default=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    args = ap.parse_args(argv)
    try:
        if args.dump:
            print(dump(args.original))
            return 0
        if not args.changes or not args.output:
            ap.error("give CHANGES.json and -o REVISED.docx, or --dump")
        if args.output.resolve() == args.original.resolve():
            ap.error("the output must be a new file; the original is never overwritten")
        changes = json.loads(args.changes.read_text(encoding="utf-8"))
        if not isinstance(changes, list):
            raise ChangeError("CHANGES.json must hold a list of changes")
        errors = apply_changes(args.original, changes, args.output, args.author, args.date)
    except (OSError, zipfile.BadZipFile, ET.ParseError, json.JSONDecodeError, ChangeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("Nothing written. Fix these changes, or deliver them in the change table:")
        print("\n".join(f"  {e}" for e in errors))
        return 1
    print(f"OK: {len(changes)} change(s) written to {args.output} as tracked changes by '{args.author}'; "
          "every citation, field and link survived.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
