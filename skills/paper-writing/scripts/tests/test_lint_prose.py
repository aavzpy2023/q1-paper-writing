import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lint_prose as lp  # noqa: E402


def lint(tmp_path, text, name="s.tex", **kw):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return lp.lint_files([p], **kw)


def rules(report, level=None):
    return [f.rule for f in report.findings if level is None or f.level == level]


def test_blocking_word_reported_on_its_source_line(tmp_path):
    text = "\\section{Intro}\n\\begin{equation}\na=b\n\\end{equation}\nWe delve into the data.\n"
    r = lint(tmp_path, text)
    hit = [f for f in r.findings if f.rule == "delve"]
    assert hit and hit[0].line == 5 and hit[0].level == "blocking"


def test_comments_are_ignored(tmp_path):
    r = lint(tmp_path, "We measured R2. % this is crucial\n")
    assert "crucial" not in rules(r)


def test_robust_technical_sense_is_allowed(tmp_path):
    r = lint(tmp_path, "We fitted a robust regression with robust standard errors.\n")
    assert "robust" not in rules(r)


def test_robust_as_praise_is_flagged(tmp_path):
    r = lint(tmp_path, "The model shows robust performance.\n")
    assert "robust" in rules(r, "review")


def test_significant_needs_a_test_in_the_sentence(tmp_path):
    ok = lint(tmp_path, "The gap was significant ($p = 0.01$, Wilcoxon test).\n")
    bad = lint(tmp_path, "This is a significant improvement over prior work.\n", name="b.tex")
    assert "significant" not in rules(ok)
    assert "significant" in rules(bad)


def test_technical_landscape_allowed(tmp_path):
    r = lint(tmp_path, "The free-energy landscape has two minima. The activity landscape is rugged.\n")
    assert "landscape" not in rules(r)


def test_missing_bib_key_is_blocking(tmp_path):
    bib = tmp_path / "r.bib"
    bib.write_text("@article{smith2020,\n title={x}\n}\n")
    r = lint(tmp_path, "As shown before~\\cite{smith2020, ghost2021}.\n", bib=[bib])
    missing = [f.match for f in r.findings if f.rule == "missing-bib-key"]
    assert missing == ["ghost2021"]


def test_acronym_used_before_definition(tmp_path):
    r = lint(tmp_path, "The GNN was trained. A graph neural network (GNN) is a model.\n")
    assert "acronym-before-definition" in rules(r)


def test_acronym_defined_in_context_file(tmp_path):
    ctx = tmp_path / "intro.tex"
    ctx.write_text("We use the mean absolute error (MAE).\n")
    r = lint(tmp_path, "The MAE dropped.\n", context=[ctx])
    assert not [f for f in r.findings if f.rule.startswith("acronym")]


def test_plural_acronym_counts_as_defined(tmp_path):
    r = lint(tmp_path, "A graph neural network (GNN) learns. GNNs are popular.\n")
    assert not [f for f in r.findings if f.rule.startswith("acronym")]


def test_typed_values_flagged_but_not_layout_numbers(tmp_path):
    text = ("\\newcommand{\\X}{0.83}\n"
            "\\includegraphics[width=0.8\\textwidth]{fig.pdf}\n"
            "\\vspace{2.5mm}\n"
            "We reached $R^2 = 0.83$ and 12.5\\% fewer errors.\n")
    r = lint(tmp_path, text, numbers=True)
    typed = sorted(f.match for f in r.findings if f.rule == "typed-value")
    assert typed == ["0.83", "12.5\\%"]
    assert all(f.line == 4 for f in r.findings if f.rule == "typed-value")


def test_macro_values_are_not_typed_values(tmp_path):
    r = lint(tmp_path, "We reached $R^2 = \\MorganRTwoMean \\pm \\MorganRTwoStd$.\n", numbers=True)
    assert "typed-value" not in rules(r)


def test_consecutive_connectors_flagged(tmp_path):
    r = lint(tmp_path, "We trained it. Moreover, we tuned it. Furthermore, we tested it.\n")
    assert "connector-chain" in rules(r)


def test_monotone_rhythm_flagged(tmp_path):
    text = " ".join("The model was trained on the full data set today." for _ in range(10)) + "\n"
    r = lint(tmp_path, text)
    assert "monotone-rhythm" in rules(r)


def test_varied_rhythm_not_flagged(tmp_path):
    text = ("It failed. We then retrained the ensemble on all twelve targets with the same nested protocol, "
            "keeping every outer fold untouched by the search. The error halved. "
            "Each of the five repeats used a different seed for the inner split, so the variance we report "
            "includes the instability of model selection itself. That variance was small. "
            "Scaffold splits cost more. A pretrained network closed most of the gap on the two largest sets, "
            "though not on the smallest. Nothing else did.\n")
    r = lint(tmp_path, text)
    assert "monotone-rhythm" not in rules(r)


def test_markdown_code_blocks_ignored(tmp_path):
    text = "We fit it.\n\n```\ndelve()\n```\n\nThat worked.\n"
    r = lint(tmp_path, text, name="s.md")
    assert "delve" not in rules(r)


def test_abbreviations_do_not_split_sentences():
    s = lp.segment("Results (e.g. Fig. 2) agree with Smith et al. 2020. Next sentence here.")
    assert len(s) == 2


def test_summary_closer_flagged(tmp_path):
    text = "We trained it. We tested it. Overall, the method works well.\n"
    r = lint(tmp_path, text)
    assert "summary-closer" in rules(r)


def test_main_exit_codes(tmp_path):
    clean = tmp_path / "c.tex"
    clean.write_text("The error fell from 0.4 to 0.2 units.\n")
    dirty = tmp_path / "d.tex"
    dirty.write_text("This plays a crucial role.\n")
    assert lp.main([str(clean)]) == 0
    assert lp.main([str(dirty)]) == 1
    assert lp.main([str(tmp_path / "nope.tex")]) == 2


def test_json_output(tmp_path):
    p = tmp_path / "d.tex"
    p.write_text("We leverage a cutting-edge model.\n")
    out = tmp_path / "o.json"
    lp.main([str(p), "--json", str(out)])
    import json
    data = json.loads(out.read_text())
    assert {f["rule"] for f in data["findings"]} >= {"leverage", "cutting-edge"}


def _make_docx(path, paragraphs, deleted=None):
    import zipfile
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    body = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in paragraphs)
    if deleted:
        body += f"<w:p><w:del><w:r><w:delText>{deleted}</w:delText></w:r></w:del><w:r><w:t>Kept text.</w:t></w:r></w:p>"
    xml = f'<?xml version="1.0"?><w:document {w}><w:body>{body}</w:body></w:document>'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", xml)


def test_docx_findings_use_paragraph_numbers(tmp_path):
    p = tmp_path / "draft.docx"
    _make_docx(p, ["We trained the model on the data.", "This plays a crucial role in the result."])
    r = lp.lint_files([p])
    hit = [f for f in r.findings if f.rule == "crucial"]
    assert hit and hit[0].line == 2
    assert "¶" in lp.format_report(r)


def test_docx_tracked_deletions_are_ignored(tmp_path):
    p = tmp_path / "rev.docx"
    _make_docx(p, ["The error fell."], deleted="We delve into it.")
    r = lp.lint_files([p])
    assert "delve" not in rules(r)


def test_uncited_attribution_flagged(tmp_path):
    r = lint(tmp_path, "Previous studies have shown that fingerprints work well on small sets.\n")
    assert "uncited-attribution" in rules(r)


def test_cited_attribution_not_flagged(tmp_path):
    tex = lint(tmp_path, "Previous studies have shown this~\\cite{a2020}.\n")
    md = lint(tmp_path, "As reported by Smith et al. (2020), the gap closes.\n", name="a.md")
    num = lint(tmp_path, "It has been shown that the gap closes [3, 4].\n", name="b.md")
    ay = lint(tmp_path, "It is well known that the gap closes (Lee and Park, 2019).\n", name="c.md")
    ph = lint(tmp_path, "Several studies found the same [CITE: closing gap].\n", name="d.md")
    pandoc = lint(tmp_path, "It has been shown that the gap closes [@lee2019; @park2020].\n", name="e.qmd")
    for r in (tex, md, num, ay, ph, pandoc):
        assert "uncited-attribution" not in rules(r)


def test_wide_range_with_either_article(tmp_path):
    for text in ("It covers a vast array of tasks.\n", "It covers the vast array of tasks.\n"):
        assert "wide-range" in rules(lint(tmp_path, text), "review")


# Languages

ES_IA = ("Cabe destacar que los modelos juegan un papel crucial en este ámbito. "
         "En este sentido, el enfoque arroja nueva luz sobre la predicción y sienta las bases del diseño.\n")
ES_TECH = ("El estado fundamental se calculó con regresión robusta. La lisina es un aminoácido esencial. "
           "La diferencia fue significativa (p < 0,01; prueba de Wilcoxon). Los datos inéditos están en Zenodo.\n")


def test_spanish_is_detected_and_uses_its_lexicon(tmp_path):
    r = lint(tmp_path, ES_IA, name="es.md")
    assert r.stats[0].lang == "es"
    assert {"cabe-destacar", "papel-clave", "crucial", "arrojar-luz", "allanar-camino"} <= set(rules(r, "blocking"))


def test_spanish_technical_senses_are_allowed(tmp_path):
    r = lint(tmp_path, ES_TECH, name="es.md")
    assert not {"fundamental", "robusto", "esencial", "significativo", "inédito"} & set(rules(r))


def test_english_text_keeps_the_english_lexicon(tmp_path):
    r = lint(tmp_path, "We delve into the data and the results are crucial for the field.\n", name="en.md")
    assert r.stats[0].lang == "en"
    assert {"delve", "crucial"} <= set(rules(r, "blocking"))


def test_unsupported_language_gets_neutral_checks_only(tmp_path):
    pt = "Os resultados não são uma surpresa. A análise com os dados do estudo foi feita pelo grupo.\n"
    r = lint(tmp_path, pt, name="pt.md")
    assert r.stats[0].lang == "pt"
    assert not [f for f in r.findings if f.rule not in {"monotone-rhythm", "long-sentence"}]


def test_lang_option_forces_the_lexicon(tmp_path):
    r = lint(tmp_path, "Cabe destacar el resultado.\n", name="x.md", lang="en")
    assert r.stats[0].lang == "en" and "cabe-destacar" not in rules(r)


def test_spanish_sentences_split_on_inverted_marks_and_accented_capitals():
    s = lp.segment("Falló el modelo. ¿Por qué falló? Él lo explica. Éste es el caso.")
    assert [x.text for x in s] == ["Falló el modelo.", "¿Por qué falló?", "Él lo explica.", "Éste es el caso."]


def test_spanish_abbreviations_do_not_split():
    assert len(lp.segment("Se usaron disolventes, p. ej. etanol, y aprox. 20 muestras.")) == 1


def test_spanish_structure_checks(tmp_path):
    text = ("Además, el error bajó. Asimismo, el tiempo se redujo. Esto demuestra que funciona. "
            "El modelo es eficiente, escalable y fiable.\n")
    r = set(rules(lint(tmp_path, text, name="es.md")))
    assert {"connector-chain", "bare-demonstrative", "adjective-triad"} <= r


def test_spanish_citation_forms_count_as_citations(tmp_path):
    for cite in ("(López y García, 2019)", "(Núñez et al., 2020)", "López y García (2019)", "[3]"):
        r = lint(tmp_path, f"Diversos estudios han mostrado lo mismo {cite}.\n", name="es.md")
        assert "uncited-attribution" not in rules(r), cite
    r = lint(tmp_path, "Diversos estudios han mostrado lo mismo.\n", name="es.md")
    assert "uncited-attribution" in rules(r)


def test_decimal_comma_typed_values_in_spanish_latex(tmp_path):
    tex = "El modelo alcanzó 0,74 y 0{,}81, con un 85,2\\% de aciertos en los datos del estudio.\n"
    r = lint(tmp_path, tex, name="es.tex", numbers=True)
    typed = sorted(f.match for f in r.findings if f.rule == "typed-value")
    assert typed == ["0,74", "0{,}81", "85,2\\%"]


def test_placeholders_are_reported_and_not_taken_for_acronyms(tmp_path):
    text = "The rate rose [CITE: source of the rate] to [VALUE: rate, from Table 2] for [NAME: assay].\n"
    r = lint(tmp_path, text, name="p.md")
    assert "acronym-undefined" not in rules(r)
    assert rules(r).count("placeholder") == 3
