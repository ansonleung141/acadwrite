---
name: academic-writing
description: "Use when writing or checking academic essays/reports/labs."
version: 2.0.0
author: Hermes Agent (built for the author)
license: MIT
metadata:
  hermes:
    tags: [writing, academic, essay, report, lab, quality-gates, citations, revision-guard, voice]
    category: productivity
    related_skills: [humanizer, university-coursework, docx, pdf, grounded-citations]
---

# Academic Writing System — acadwrite v2

## When to Use

Load when the author asks to write, draft, revise, check, humanize, or de-AI an
academic essay, report, lab write-up, or any university prose deliverable
(STEM or not), or asks for a writing-quality analysis. Loading this skill IS
the single entry point: follow the phases below and call the CLI at each gate.

Goal: a top-band undergraduate document that the author understands, can defend
out loud, and that reads like him at his best. Research behind every rule:
~/.hermes/academic-writing/research/ (01-craft … 08-pipeline-evidence) and
ROADMAP-v2.md.

## Toolkit (CLI)

| Command | Purpose |
|---|---|
| `acadwrite new "<title>" --type essay\|report\|lab --cite ieee\|apa\|harvard` | Scaffold a project dir (brief, notes, outline, draft sections) |
| `acadwrite qa FILE --genre essay\|report\|lab [--section abstract\|intro\|methods\|results\|discussion\|conclusion]` | Quality gate: 6 scored rows vs data/bands.json; exit 0 PASS / 1 WARN / 2 FAIL / 3 INSUFFICIENT |
| `acadwrite detect FILE` | Stylistic AI-likeness (revision signal, never an authorship verdict) |
| `acadwrite humanize FILE` | Style-revision brief (what to change and why) |
| `acadwrite guard BEFORE AFTER` | Revision guard: protected spans survived + no padding/flattening; exit 0 clean / 2 violation |
| `acadwrite citecheck PROJECT [--offline]` | Claim ledger + Crossref DOI check + copied-text check; exit 0/1/2 |
| `acadwrite metrics FILE --json` | Raw metrics (for diagnosis) |
| `acadwrite bench stats\|bands\|alarm CORPUS` | Corpus calibration (author-only review step) |

Every command accepts `.txt`, `.md` or `.docx`. Data files in
~/.hermes/academic-writing/data/ are frozen by tests: bands.json changes only
after the author reviews `acadwrite bench bands` output.

## Workflow

**P0 Intake.** Fill 00-brief.md: assignment prompt, rubric, word limit,
citation style, deadline, genre (essay/report/lab). Ask the author only for what
is not derivable from the course files.

**P1 Research.** Real sources only (library DBs, arXiv, course texts). One
`## S<n> Author (Year)` block per source in 01-research-notes.md with the
full citation, DOI, key claims and exact quotes with page/§. Record every
claim the draft will make in claims.json (id, text, source_ids, quote — the
quote copied from the notes block). Run `acadwrite citecheck PROJECT`: every
FAIL is fixed before drafting (no uncited claim, every quote found in its
source's notes, every DOI resolves to the right paper).

**P2 Outline.** Thesis/aim + argument map (claim → evidence → warrant) or
IMRaD plan in 02-outline.md, plus a terminology ledger. the author signs off for
graded work.

**P3 Draft.** Section by section with the T04 drafters in
references/prompts.md, using the v2 pin (references/prompts.md, "PIN v2"):
thesis verbatim, the section's job, previous/next seam sentences, at most
five ledger terms, and the claim IDs this section may use — nothing more.
The hard rules (source-lock, no invented numbers, thesis unchanged) go first
and are repeated last. After each section run T19 (pin compliance check).

**P3.5 Coherence pass.** Assemble the draft and run T20 (global coherence
controller): thesis drift, repeated claims, undefined or shifting terms,
broken seams, order vs outline. Fix before critique.

**P4 Critique.** T05 adversarial review with the rubric's top three
criteria. Every objection quotes the draft verbatim (discard any that do
not); give the three most likely reasons the draft misses the top band,
ranked, each with quoted evidence and a fix. Attack warrants, not wording.

**P5 Revise — two passes, each followed by the guard.**
Pass 1 concision (Williams/Zinsser: characters as subjects, actions as
verbs, old→new). Pass 2 voice + register: apply references/voice-author.md
PATTERNS (what he deletes, adds, joins, reorders) and the hedge ladder on
causal claims only (demonstrates > shows > indicates > suggests > may).
After EACH pass: save the before/after files and run
`acadwrite guard before.md after.md`. Exit 2 means a number, unit,
citation or identifier changed, or the text padded/flattened: undo that
edit. Stop when a pass makes no rubric-relevant change. Voice rules govern
texture only; claim-evidence-warrant, causal hedges and load-bearing
transitions always stay. Fix all grammar and spelling — never copy his
errors.

**P6 Quality gate.** `acadwrite qa FILE --genre <genre> [--section <s>]` per
section, then the whole document (`--genre` only). Six rows are scored
(Flesch Reading Ease, mean sentence length, sentence-length SD, hedges,
nominalizations, transition-marked sentences); the other ten are INFO and
never change the verdict. Verdict: any FAIL row, a high detector band, or
4+ WARN rows → FAIL; 1–3 WARN → WARN; else PASS. Under 300 words the
register rows are n/a; under 100 words the verdict is INSUFFICIENT. In
`--genre lab` the register and cohesion rows are report-only — the author's plain
lab register is not a defect, never inflate it. Bands are wide seed bands
from published norms: a WARN is a prompt to look, not an order to rewrite.
Fix a WARN only when a marker would notice the same thing.

**P7 Style check.** `acadwrite detect` reports stylistic AI-likeness. If
the band is moderate or above, run `acadwrite humanize` and apply the
`humanizer` skill patterns as writing advice (puffery, copula avoidance,
significance inflation, uniform rhythm, repetitive openers), then
`acadwrite guard`. The aim is prose that sounds like a specific competent
student — never "beating a detector". Detectors misclassify human writing
often (61.3% false positives on non-native writers), and humanizer-style
paraphrasing measurably damages prose; the guard exists to stop exactly
that damage.

**P8 Proofread + references.** `acadwrite citecheck PROJECT` clean (no
FAIL); every in-text citation ↔ reference list; format per style (IEEE:
numbered by first citation, a source keeps its number; APA 7: "et al." from
the first citation for 3+ authors; Harvard: the course's named variant).
Mechanics sweep (≤1 error per page for the top band).

**P9 Final QA + delivery.** `acadwrite qa` exit 0 or accepted WARNs (each
with a one-line reason in the changelog); read aloud once; deliver the
document, the changelog, and an AI-use statement from
references/ai-use-statement.md for the author to edit and include where the
course requires it.

## Rules that apply in every phase

- Source-lock: cite only what is in the notes; mark anything else
  [NOT IN SOURCES] and resolve it before it reaches the draft.
- Numbers, formulas, table rows and identifiers stay byte-identical through
  every pass — `acadwrite guard` proves it.
- Show the author the outline, each section draft, and the final version; he
  reviews, approves, records demos and submits.
- Never hand the student a finished piece he has not engaged with: the
  workflow's checkpoints (outline sign-off, section review, read-aloud) are
  what keep the work his.

## Integrity note

A drafting and revising partner, not an authorship substitute. Undisclosed
AI-generated submission violates PolyU's academic-integrity policy. Use the
AI-use statement; the strongest protection is work the author understands and
can defend out loud.

## Maintaining the toolkit

- Tests: `cd ~/.hermes/academic-writing && ~/.hermes/bin/uvx pytest tests/ -q`
  (pytest is not in the Hermes venv). Golden snapshots regenerate only with
  `ACADWRITE_UPDATE_GOLDEN=1`, reviewed as a diff.
- Recalibration: collect ≥30 human documents per cell into a corpus
  (layout in acadwrite/bench.py), run `acadwrite bench alarm` and
  `acadwrite bench bands`, review the candidates with the author, then edit
  data/bands.json and the frozen contract in tests/test_bands.py together.

## References
- references/prompts.md — prompt library (T01–T20); PIN v2 at the top
- references/voice-author.md — the author's voice patterns + voice-matched rewrite prompt
- references/ai-use-statement.md — AI-use disclosure template
- references/craft.md — process, CARS/IMRaD, tense per section, citation styles, move templates
- references/metrics.md — metric formulas and implementation notes
- references/detection.md — detector mechanics and reliability evidence
