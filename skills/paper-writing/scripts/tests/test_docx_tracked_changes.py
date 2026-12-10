import json
import re
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_docx_fields as cf  # noqa: E402
import docx_tracked_changes as tc  # noqa: E402

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" mc:Ignorable="w14"')
ZOTERO = 'ADDIN ZOTERO_ITEM CSL_CITATION {"citationID":"a1","citationItems":[{"id":7}]}'


def run(text):
    return f'<w:r><w:rPr><w:i/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r>'


def cite(shown="(Lee, 2019)"):
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText> {ZOTERO} </w:instrText></w:r>'
            f'<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>{shown}</w:t></w:r>'
            f'<w:r><w:fldChar w:fldCharType="end"/></w:r>')


def make(path, *paragraphs):
    body = "".join(f"<w:p>{p}</w:p>" for p in paragraphs)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml",
                   f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<w:document {NS}><w:body>{body}</w:body></w:document>')
    return path


def texts(path, reject=False):
    xml = zipfile.ZipFile(path).read("word/document.xml").decode()
    if reject:
        xml = re.sub(r'<w:ins w:id="\d+" w:author="paper-writing"[^>]*>.*?</w:ins>', "", xml)
        xml = re.sub(r'<w:del w:id="\d+" w:author="paper-writing"[^>]*>(.*?)</w:del>',
                     lambda m: m.group(1).replace("w:delText", "w:t"), xml)
    paras = tc.Paragraphs(tc.parse_document(xml.encode()))
    return [paras.text(i) for i in range(len(paras.items))]


def apply(tmp_path, changes, *paragraphs):
    src = make(tmp_path / "in.docx", *paragraphs)
    out = tmp_path / "out.docx"
    return src, out, tc.apply_changes(src, changes, out, "paper-writing", "2026-01-01T00:00:00Z")


def test_rewording_around_a_citation_is_tracked_and_reversible(tmp_path):
    src, out, errors = apply(tmp_path, [{"find": "Prior work has shown that the gap closes",
                                         "replace": "Lee showed that the gap closes"}],
                             run("Prior work has shown that the gap closes ") + cite() + run("."))
    assert errors == []
    assert texts(out) == ["Lee showed that the gap closes (Lee, 2019)."]
    assert texts(out, reject=True) == texts(src)
    assert cf.compare(cf.inventory(src), cf.inventory(out))["ok"]
    xml = zipfile.ZipFile(out).read("word/document.xml").decode()
    assert "<w:del " in xml and "<w:ins " in xml and "<w:i />" in xml.split("<w:ins ")[1]


def test_change_that_would_remove_a_citation_is_refused_and_nothing_written(tmp_path):
    _, out, errors = apply(tmp_path, [{"find": "closes (Lee, 2019)", "replace": "closes"}],
                           run("The gap closes ") + cite())
    assert errors and "citation" in errors[0]
    assert not out.exists()


def test_unchanged_citation_inside_the_find_span_is_fine(tmp_path):
    _, out, errors = apply(tmp_path, [{"find": "closes (Lee, 2019) quickly", "replace": "closes (Lee, 2019) fast"}],
                           run("The gap closes ") + cite() + run(" quickly."))
    assert errors == []
    assert texts(out) == ["The gap closes (Lee, 2019) fast."]


def test_insertion_right_after_a_citation_uses_the_next_run(tmp_path):
    _, out, errors = apply(tmp_path, [{"find": "(Lee, 2019). It", "replace": "(Lee, 2019). Here it"}],
                           run("Known ") + cite() + run(". It holds."))
    assert errors == []
    assert texts(out) == ["Known (Lee, 2019). Here it holds."]


def test_ambiguous_find_is_refused_unless_paragraph_is_given(tmp_path):
    paras = (run("The value rose."), run("The value rose."))
    _, _, errors = apply(tmp_path, [{"find": "value rose", "replace": "value fell"}], *paras)
    assert "2 times" in errors[0]
    _, out, errors = apply(tmp_path, [{"find": "value rose", "replace": "value fell", "paragraph": 2}], *paras)
    assert errors == [] and texts(out) == ["The value rose.", "The value fell."]


def test_several_changes_in_one_paragraph(tmp_path):
    _, out, errors = apply(tmp_path, [{"find": "very large", "replace": "large"},
                                      {"find": "in a robust way", "replace": "across seeds"}],
                           run("A very large effect held in a robust way."))
    assert errors == []
    assert texts(out) == ["A large effect held across seeds."]


def test_root_namespaces_and_ids_are_preserved(tmp_path):
    existing = '<w:ins w:id="41" w:author="Ana"><w:r><w:t>old edit </w:t></w:r></w:ins>'
    _, out, errors = apply(tmp_path, [{"find": "Text here", "replace": "Text there"}], existing + run("Text here."))
    assert errors == []
    xml = zipfile.ZipFile(out).read("word/document.xml").decode()
    assert xml.startswith('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>')
    assert 'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"' in xml and 'mc:Ignorable="w14"' in xml
    new_ids = [int(i) for i in re.findall(r'w:id="(\d+)" w:author="paper-writing"', xml)]
    assert new_ids and min(new_ids) > 41 and len(set(new_ids)) == len(new_ids)


def test_other_authors_tracked_insertions_are_protected(tmp_path):
    existing = '<w:ins w:id="1" w:author="Ana"><w:r><w:t>her words</w:t></w:r></w:ins>'
    _, _, errors = apply(tmp_path, [{"find": "her words", "replace": "my words"}], existing)
    assert errors and "tracked change" in errors[0]


def test_dump_numbers_paragraphs_like_the_lint(tmp_path):
    src = make(tmp_path / "d.docx", run("First."), "", run("Third ") + cite())
    assert tc.dump(src) == "¶1: First.\n¶3: Third (Lee, 2019)"


def test_cli_refuses_to_overwrite_the_original(tmp_path):
    src = make(tmp_path / "in.docx", run("Text."))
    changes = tmp_path / "c.json"
    changes.write_text(json.dumps([{"find": "Text", "replace": "Words"}]))
    with pytest.raises(SystemExit):
        tc.main([str(src), str(changes), "-o", str(src)])
    assert tc.main([str(src), str(changes), "-o", str(tmp_path / "out.docx")]) == 0
