# Languages: who reads what, drafting from another language, writing in Spanish

## Contents
1. Three languages, kept apart
2. Choosing the manuscript's language
3. From a draft in another language to an English paper
4. Writing or polishing in Spanish
5. Other languages

## 1. Three languages, kept apart

- **The conversation, the notes and the report** are in the language the user
  writes to you in.
- **The manuscript** is in the language of the venue.
- **The lint** detects each file's language: English and Spanish have their
  own lexicon, and any other language gets the language-neutral checks only.
  `--lang` forces one when detection is wrong (a short file, or an English
  abstract inside a Spanish thesis).

## 2. Choosing the manuscript's language

The venue decides it, not the user's language. Almost every Q1 and Q2
journal publishes in English. Regional journals (SciELO, Redalyc, many
national society journals) publish in Spanish or Portuguese, often with the
title, abstract and keywords required in English too. Check the guide for
authors (Phase 0).

When a venue requires the abstract in two languages, write both from the
same facts. The second one is written in its own language, not translated
sentence by sentence. Its numbers, claims and hedges must match the first
exactly: check them against each other in Phase 4, step 4.

## 3. From a draft in another language to an English paper

This is `write` mode ("pásalo al inglés", "tengo el borrador en español").
The draft is **content, not wording**. Its claims, numbers, citations and the
order of its argument are kept. Its sentences are not.

1. **Inventory the draft as a source.** Its claims go into the claim-evidence
   matrix like any other source, and its numbers into the values ledger with
   the draft as their location. A number in the draft that no data file backs
   is flagged in the report, as it would be in any language.
2. **Build the glossary before writing.** For each technical term, record the
   source term and the English term. Take the English term from, in this
   order: the English papers in the project's references (the field's
   usage), the field's standard nomenclature, the user. When unsure, mark it
   `to confirm`. Unconfirmed terms go under "Open questions" in
   `paper_idea.md`, and move to "Terms" only when the user confirms them.
3. **Write each paragraph fresh** from the Phase 2 plan, in English and with
   `references/style.md` applied. Don't translate sentence by sentence:
   translated sentences keep the source language's structure and read as
   translated.
4. **Don't translate names.** Institutions, programs, regulations, local
   datasets and place names keep their official form. Add an English gloss
   in parentheses only when the user gives it or the institution uses it.
5. **The report adds two lists:** the terms to confirm, and the passages where
   the draft was ambiguous and you had to choose a reading. Quote each one
   with the reading you chose.
6. **Carry the argument into `paper_idea.md`.** Step 1 has just extracted
   everything the file holds, so this is the moment to fill it in. If it exists,
   update it. If not, offer to create it, once, as SKILL.md says.
   - Claims, numbers, story and target come from the draft: they are the
     authors' own, so they go in as such.
   - What you inferred goes under "Open questions" until the user confirms
     it: the one-sentence contribution you condensed, an ambiguous reading
     from step 5.
   - "Terms" gets a column for the draft's language (`Concept | Term used |
     Source term | Not`). A term moves there from "Open questions" once the
     user confirms it, so the next session, and every later section, uses
     the same English term.
   - Write the file in the language the user works in. The terms stay in
     both.

**What changes from Spanish to English, and from Portuguese, which behaves
the same way:**

- **Sentence length**: Spanish chains subordinate clauses and gerunds. Split
  them: one claim per sentence, subject and verb first.
- **Impersonal `se`** ("se analizaron", "se observó") becomes "we analysed"
  or a passive voice, whichever the venue prefers. Keep one choice for the
  whole paper.
- **Nominalisations** ("la realización del análisis permitió la
  identificación de") become verbs ("the analysis identified").
- **Hedges**: "podría sugerir", "parecería indicar" become one hedge,
  calibrated with the claim ladder (`references/style.md` §3).
- **Numbers**: a decimal comma becomes a point, and a thousands point
  becomes a comma or a thin space, per the venue. The value never changes,
  and the ledger records the source as written.

**False friends** that change the meaning in a scientific text:

| Spanish | Means | Not |
|---|---|---|
| actual, actualmente | current, currently | actual, actually |
| eventual, eventualmente | possible, possibly | eventual, eventually |
| sensible | sensitive | sensible |
| consistente | solid, firm | consistent (coherent) |
| evidencia(s) | evidence (uncountable) | evidences |
| significativo | significant **only** after a test; otherwise substantial | |
| ensayo | assay, test, trial (by context) | essay |
| compromiso | trade-off (by context) | compromise |
| librería (software) | library | bookstore |
| rango | range | rank |
| constatar | confirm, find | constate |
| colapsar | fail, overload | collapse (except literal) |

## 4. Writing or polishing in Spanish

`references/style.md` applies in full: specific over evaluative, the claim
ladder, one point per paragraph, no generated-sounding structure. The lint
uses `lexicon_es.json`.

Unlike the English list, which follows vocabulary measured in post-2023
papers, the Spanish list is a style judgement: no equivalent study exists
yet for Spanish. Treat its review items with that in mind.

Spanish conventions the venue may override:

- **Titles** in sentence case: only the first word and proper nouns are
  capitalised.
- **Numbers**: decimal comma or point, as the journal uses. Thousands are
  separated by a thin space (10 000), never a point. A space before `%`
  (85 %), per the RAE and the SI, unless the journal does otherwise.
- **Months and units** in lower case; accents on capitals (Él, Á).
- **Voice**: impersonal `se` or first person plural, as the journal uses.
  Avoid "fue realizado por", a calque of the English passive.
- **Gerund of posteriority** ("se midió la actividad, obteniéndose un
  valor de…"): use two clauses ("se midió la actividad; el valor fue…").
- **Quotes**: « » (RAE) or " ", as the journal uses.

## 5. Other languages

Write and polish in Portuguese, French, German or any other language when
the user asks. The style rules apply. The lint reports the language it
detected and runs only the checks that don't depend on vocabulary:
structure statistics, citations, placeholders, acronyms and numbers. Say
this in the report, so nobody reads a clean lint as a clean text.
