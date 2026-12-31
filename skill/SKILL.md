---
name: academic-writing
description: "Use when writing or checking academic essays/reports/labs."
version: 2.2.0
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

**Language routing.** `acadwrite` auto-detects Chinese (`--lang zh` to force).
For Traditional-Chinese coursework (CHC1CM15P, CRCW) load
references/chinese-academic.md and run every gate in zh mode: 書面語繁體
only — never spoken Cantonese; 口語／粵語 markers must be 0; 簡體 must be 0;
citation follows the course (PolyU history often uses footnotes/Chicago-style
notes; the ELC APA rule is for ELC-assessed English work only).

## Toolkit (CLI)

| Command | Purpose |
|---|---|
| `acadwrite new "<title>" --type essay\|report\|lab --cite ieee\|apa\|harvard` | Scaffold a project dir (brief, notes, outline, draft sections) |
| `acadwrite qa FILE --genre essay\|report\|lab [--section …] [--lang auto\|en\|zh]` | Quality gate: scored rows vs data/bands.json (6 for essay/report full text, fewer for lab and section cells); exit 0 PASS / 1 WARN / 2 FAIL / 3 INSUFFICIENT. zh text auto-switches to data/bands_zh_seed.json |
| `acadwrite detect FILE` | Stylistic AI-likeness (revision signal, never an authorship verdict) |
| `acadwrite humanize FILE` | Style-revision brief (what to change and why) |
| `acadwrite guard BEFORE AFTER` | Revision guard: protected spans survived + no padding/flattening/text loss; exit 0 clean / 2 violation |
| `acadwrite citecheck PROJECT [--offline]` | Claim ledger + Crossref DOI check + copied-text check; exit 0 clean / 1 warnings / 2 fails / 3 no readable claims.json |
| `acadwrite metrics FILE --json` | Raw metrics (for diagnosis) |
| `acadwrite bench stats\|alarm CORPUS`, `bench bands CORPUS OUT` | Corpus calibration (agent builds the corpus and runs the review; the author supplies target-genre documents he owns and approves edge changes) |

Every command accepts `.txt`, `.md` or `.docx` (except `new`, `citecheck` and
`bench`, which take a title, a project directory and a corpus directory).
Exit 2 can also mean the file was unreadable or a flag value was invalid —
check stderr before reading a gate result. Data files in
~/.hermes/academic-writing/data/ are frozen by tests: bands.json changes only
after the author reviews `acadwrite bench bands` output.

## Workflow

**P0 Intake.** Fill 00-brief.md: assignment prompt, rubric, word limit,
citation style, deadline, genre (essay/report/lab), and the **style
authority** — the department brief wins, then the ELC/EWR guide if the
subject is EWR-assessed, then the skill defaults (references/polyu-elc.md).
Record the instruction word (analyse, evaluate, discuss, justify, …) and what
it demands. Ask the author only for what is not derivable from the course files.

**P1 Research.** Real sources only (library DBs, arXiv, course texts). One
`## S<n> Author (Year)` block per source in 01-research-notes.md with the
full citation, DOI, key claims and exact quotes with page/§. Record every
claim the draft will make in claims.json — claims (id, text, source_ids,
quote) and a `sources` array (id, citation, doi); this is the shape
`acadwrite new` scaffolds, and a claim quoting `S1` without a `sources`
entry fails citecheck. The quote is copied verbatim from the notes block.
Run `acadwrite citecheck PROJECT`: every FAIL is fixed before drafting (no
uncited claim, every quote found in its source's notes, every DOI resolves
to the right paper). citecheck proves the quote is in YOUR notes; it does
not audit the source itself — do that with T06 before P5.

**P2 Outline.** Thesis/aim + argument map (claim → evidence → warrant) or
IMRaD plan in 02-outline.md, plus a terminology ledger. For PolyU essays the
opening is a **general statement** — not a rhetorical question or an anecdote
(CILL); the introduction defines key terms and ends with a roadmap. the author
signs off for graded work.

**P3 Draft.** Section by section with the T04 drafters in
references/prompts.md, using the v2 pin (references/prompts.md, "PIN v2";
it supersedes T04's long pin — prepend PIN v2, not the old pin): thesis
verbatim, the section's job, previous/next seam sentences, at most five
ledger terms, and the claim IDs this section may use — nothing more. The
hard rules (source-lock, no invented numbers, thesis unchanged) go first
and are repeated last. Never invent a citation: 55% of GPT-3.5 citations
are fabricated (Nature 2023). citecheck proves traceability; T06 audits
the sources themselves. After each section run T19 (pin compliance check).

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
citation or identifier changed, or the text padded/flattened/was largely
deleted: undo that edit. (Exit 2 can also mean a file or flag was
unreadable — check stderr.) Stop when a pass makes no rubric-relevant
change. Voice rules govern
texture only; claim-evidence-warrant, causal hedges and load-bearing
transitions always stay. PolyU ELC register checks for ELC/EWR-assessed work
(references/polyu-elc.md): no contractions; no *you/we* addressing the reader;
no rhetorical questions; tentative language for uncertain claims
(*may/might/appears/seems*; avoid *always/every*); *furthermore/moreover* only
when the next point really is more important, otherwise *In addition/Also*;
*besides* is informal; avoid a series of short, disconnected sentences.
Fix all grammar and spelling — never copy his errors.

**P6 Quality gate.** `acadwrite qa FILE --genre <genre> [--section <s>]` per
section, then the whole document (`--genre` only). Scored rows depend on the
cell: six for essay/report full text (Flesch Reading Ease, mean sentence
length, sentence-length SD, hedges, nominalizations, transition-marked
sentences); three for lab full text (register and cohesion are report-only —
the author's plain lab register is not a defect, never inflate it); section cells
score 3–6, and `--section` selects the cell and ignores `--genre`, so a lab
section run can still score register. All other rows are INFO and never
change the verdict. Verdict: any FAIL row, a high detector band, or 4+ WARN
rows → FAIL; 1–3 WARN → WARN; else PASS. Run the gate on ≥300 words: below
that the register, diversity and cohesion rows are n/a (MTLD, AWL% and
per-1000-word rates are unstable); below 100 words the verdict is
INSUFFICIENT. Readability scores are small multiples: report the band table,
never average the six indices. Bands are wide seed bands from published
norms: a WARN is a prompt to look, not an order to rewrite. Fix a WARN only
when a marker would notice the same thing.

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
FAIL; exit 3 means the ledger is missing or unreadable — fix that first);
every in-text citation ↔ reference list; format per style (IEEE:
numbered by first citation, a source keeps its number; APA 7: "et al." from
the first citation for 3+ authors; Harvard: the course's named variant).
Mechanics sweep (≤1 error per page for the top band).

**P9 Final QA + delivery.** `acadwrite qa` exit 0 or accepted WARNs (each
with a one-line reason in the changelog); for ELC/EWR-assessed work run the
PolyU pre-submission audit (references/polyu-elc.md §9) and record any
departure from the department brief; read aloud once; deliver the
document, the changelog, and an AI-use statement from
references/ai-use-statement.md for the author to edit and include where the
course requires it.

## Rules that apply in every phase

- Style precedence: the assignment brief/department sheet wins, then the ELC
  EWR guide if the subject is EWR-assessed, then this skill's defaults; the
  voice profile governs texture only (references/polyu-elc.md).
- Source-lock: cite only what is in the notes; mark anything else
  [NOT IN SOURCES] and resolve it before it reaches the draft.
- Numbers, formulas, table rows and identifiers must survive every pass:
  `acadwrite guard` checks the protected spans (numbers, units, %, citations,
  DOIs, acronyms, code) are still there, treating formatting-only edits as
  equivalent (0.5/.5, 1,000/1000, 50 %/50%). It is a safety net, not a proof
  that meaning is unchanged — read the diff too.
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
- If `acadwrite` answers like older code, check `type -a acadwrite`: a copy
  earlier on PATH shadows the launcher. Confirm with
  `python3 -m acadwrite.cli --version` run from the repo.
- Editing detect.py or guard.py? The suite pins formatting invariance (added
  tables, hard wraps and bullet lists must not move the detector score) and
  both directions of guard canonicalisation (50 %/50% clean, 45%/45 caught;
  2020a/2020b distinct; decimal comma handled). Keep those tests when you
  change the prose view or span matching — each caught a silent regression
  that ordinary fixtures missed.
- Detector features must be computed on `prose_units()` (the metrics view)
  and mapped back to file lines; never count hits in raw text and divide by
  prose words.
- Recalibration: build a corpus of ≥30 **target-genre** documents per cell
  (`calibration/build_corpus.py` pulls Europe PMC OA sections + PERSUADE
  essays; keep texts local, never committed), run `acadwrite bench stats`,
  `bench alarm CORPUS` and `bench bands CORPUS OUT`, review the candidates,
  then edit data/bands.json and the frozen contract in tests/test_bands.py
  together. Do the collection and first-pass review yourself; ask the author only
  for documents he owns and for sign-off on changed edges.
- Do NOT adopt candidate percentiles when the corpus genre differs from the
  assignment genre: published journal prose failed 29–60% of the seed rows on
  sentence length, and high-school essays sit far above the essay FRE band —
  adopting either would make the gate wrong for the author's work. Only widen a
  hard FAIL edge when it fires on genuine prose in the target genre.
  `bench stats` drops documents under 300 words, so abstract and conclusion
  cells rarely reach n≥30 from journal abstracts; keep their seed edges until
  longer samples exist. Reference statistics:
  data/calibration-reference.json and calibration/REPORT-2026-10-29.md —
  never gate edges. WARN edges are seed values; the one hard FAIL edge (mean
  sentence length) is a gross-deviation guard at 40.

## References
- references/prompts.md — prompt library (T01–T21); PIN v2 at the top
- references/polyu-elc.md — PolyU ELC/EWR conventions: essay and report
  moves, academic-style rules, synthesis, APA referencing, pre-submission audit
- references/chinese-academic.md — 中文學術寫作規範（書面語繁體、粵語→書面語
  對照、歐化修正、標點、GB/T 7714／腳注引用、AI 套語）for --lang zh work
- references/voice-author.md — the author's voice patterns + voice-matched rewrite prompt
- references/ai-use-statement.md — AI-use disclosure template
- references/craft.md — process, CARS/IMRaD, tense per section, citation styles, move templates
- references/metrics.md — metric formulas and implementation notes
- references/detection.md — detector mechanics and reliability evidence
