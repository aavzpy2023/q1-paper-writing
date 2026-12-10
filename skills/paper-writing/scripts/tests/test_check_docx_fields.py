import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_docx_fields as cf  # noqa: E402

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')
ZOTERO = 'ADDIN ZOTERO_ITEM CSL_CITATION {"citationID":"a1","citationItems":[{"id":7}]}'


def field(code, shown, instr_tag="w:instrText"):
    return (f'<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><{instr_tag} xml:space="preserve"> {code} </{instr_tag}></w:r>'
            f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:t>{shown}</w:t></w:r>'
            f'<w:r><w:fldChar w:fldCharType="end"/></w:r>')


def docx(path, *paragraphs, footnotes=None):
    body = "".join(f"<w:p>{p}</w:p>" for p in paragraphs)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {NS}><w:body>{body}</w:body></w:document>')
        if footnotes:
            z.writestr("word/footnotes.xml", f'<?xml version="1.0"?><w:footnotes {NS}>{footnotes}</w:footnotes>')
    return path


def run(tmp_path, original, revised):
    return cf.compare(cf.inventory(docx(tmp_path / "o.docx", *original)),
                      cf.inventory(docx(tmp_path / "r.docx", *revised)))


def test_reworded_text_around_intact_citation_passes(tmp_path):
    before = ['<w:r><w:t>Prior work shows this </w:t></w:r>' + field(ZOTERO, "(Lee, 2019)")]
    after = ['<w:r><w:t>Lee showed the gap closes </w:t></w:r>' + field(ZOTERO, "(Lee, 2019)")]
    result = run(tmp_path, before, after)
    assert result["ok"]
    assert result["summary"]["zotero-citation"] == {"original": 1, "revised": 1}


def test_citation_flattened_to_text_fails(tmp_path):
    before = ['<w:r><w:t>Prior work </w:t></w:r>' + field(ZOTERO, "(Lee, 2019)")]
    after = ['<w:r><w:t>Prior work (Lee, 2019)</w:t></w:r>']
    result = run(tmp_path, before, after)
    assert not result["ok"]
    assert result["missing_or_altered"][0]["kind"] == "zotero-citation"


def test_altered_field_code_counts_as_missing_and_added(tmp_path):
    result = run(tmp_path, [field(ZOTERO, "(Lee, 2019)")], [field(ZOTERO.replace('"id":7', '"id":8'), "(Lee, 2019)")])
    assert not result["ok"]
    assert result["missing_or_altered"] and result["added"]


def test_citation_deleted_under_tracked_changes_is_missing(tmp_path):
    deleted = f'<w:del w:id="1" w:author="x">{field(ZOTERO, "(Lee, 2019)", instr_tag="w:delInstrText")}</w:del>'
    result = run(tmp_path, [field(ZOTERO, "(Lee, 2019)")], [deleted])
    assert not result["ok"]


def test_citation_moved_to_another_paragraph_passes(tmp_path):
    cite = field(ZOTERO, "(Lee, 2019)")
    before = [f'<w:r><w:t>First.</w:t></w:r>{cite}', '<w:r><w:t>Second.</w:t></w:r>']
    after = ['<w:r><w:t>First.</w:t></w:r>', f'<w:r><w:t>Second.</w:t></w:r>{cite}']
    assert run(tmp_path, before, after)["ok"]


def test_kinds_are_classified():
    assert cf.field_kind("ADDIN EN.CITE <EndNote>") == "endnote-citation"
    assert cf.field_kind("ADDIN CSL_CITATION {}") == "mendeley-citation"
    assert cf.field_kind("REF _Ref123 \\h") == "cross-reference"
    assert cf.field_kind("SEQ Table \\* ARABIC") == "caption-number"
    assert cf.field_kind("PAGE") == "other-field"


def test_simple_fields_sdt_equations_and_notes_are_tracked(tmp_path):
    rich = ('<w:fldSimple w:instr=" SEQ Figure \\* ARABIC "><w:r><w:t>1</w:t></w:r></w:fldSimple>'
            '<w:sdt><w:sdtPr><w:tag w:val="MENDELEY_CITATION_v3_abc"/></w:sdtPr><w:sdtContent/></w:sdt>'
            '<m:oMath><m:r><m:t>x=1</m:t></m:r></m:oMath>'
            '<w:r><w:footnoteReference w:id="2"/></w:r>')
    result = run(tmp_path, [rich], ['<w:r><w:t>plain</w:t></w:r>'])
    missing = {i["kind"] for i in result["missing_or_altered"]}
    assert missing == {"caption-number", "mendeley-citation", "equation", "note-reference"}


def test_nested_fields_are_both_recorded(tmp_path):
    nested = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText>IF </w:instrText></w:r>'
              + field("REF _Ref1 \\h", "Table 1") +
              '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')
    inv = cf.inventory(docx(tmp_path / "n.docx", nested))
    assert {k for k, _ in inv} == {"cross-reference", "other-field"}


def test_footnotes_are_scanned(tmp_path):
    o = docx(tmp_path / "o.docx", "<w:r><w:t>x</w:t></w:r>",
             footnotes=f'<w:footnote w:id="2"><w:p>{field(ZOTERO, "(Lee, 2019)")}</w:p></w:footnote>')
    r = docx(tmp_path / "r.docx", "<w:r><w:t>x</w:t></w:r>",
             footnotes='<w:footnote w:id="2"><w:p><w:r><w:t>(Lee, 2019)</w:t></w:r></w:p></w:footnote>')
    assert not cf.compare(cf.inventory(o), cf.inventory(r))["ok"]


def test_main_exit_codes_and_json(tmp_path, capsys):
    o = docx(tmp_path / "o.docx", field(ZOTERO, "(Lee, 2019)"))
    good = docx(tmp_path / "g.docx", field(ZOTERO, "(Lee, 2019)"))
    bad = docx(tmp_path / "b.docx", "<w:r><w:t>(Lee, 2019)</w:t></w:r>")
    out = tmp_path / "r.json"
    assert cf.main([str(o), str(good)]) == 0
    assert cf.main([str(o), str(bad), "--json", str(out)]) == 1
    assert json.loads(out.read_text())["ok"] is False
    (tmp_path / "x.docx").write_text("not a zip")
    assert cf.main([str(o), str(tmp_path / "x.docx")]) == 2


def test_endnote_citations_differ_by_their_field_data(tmp_path):
    def endnote(data):
        return (f'<w:r><w:fldChar w:fldCharType="begin"><w:fldData xml:space="preserve">{data}</w:fldData>'
                '</w:fldChar></w:r><w:r><w:instrText> ADDIN EN.CITE </w:instrText></w:r>'
                '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>[1]</w:t></w:r>'
                '<w:r><w:fldChar w:fldCharType="end"/></w:r>')
    result = run(tmp_path, [endnote("QUFB"), endnote("QkJC")], [endnote("QUFB"), endnote("QUFB")])
    assert not result["ok"]
    assert cf.field_kind("ADDIN EN.CITE.DATA") == "endnote-citation-data"
