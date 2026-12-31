# acadwrite — Academic Writing System for Hermes Agent

![tests](https://github.com/ansonleung141/acadwrite/actions/workflows/tests.yml/badge.svg)

A modular toolkit + workflow for producing top-band undergraduate essays,
reports and lab write-ups, with quantitative quality gates, an AI-style
detector, and a humanization pass. Pure Python 3 stdlib, no dependencies.

Built from four parallel research threads (Purdue OWL, Harvard/UNC/MIT
writing centres, Manchester Phrasebank, Swales CARS, They Say/I Say,
prompt-engineering guides, readability/register literature, and AI-detection
benchmarks). Full notes: `research/`.

## Layout

```
acadwrite/            Python package
  metrics.py          readability, MTLD/HD-D, register, cohesion
  detect.py           AI-style indicators (phrases, burstiness, GLTR profile)
  humanize.py         humanization brief + safe word swaps
  qa.py               combined quality gate vs researched bands
  scaffold.py         project templates (essay / report / lab)
  cli.py              CLI dispatch
data/                 AWL families, 10k word-frequency ranks, phrase dictionary
research/             the four research briefs this system is built on
samples/              calibration samples + AI-flavored test text
bin/acadwrite         launcher (symlinked to ~/.local/bin/acadwrite)
```

## Commands

```
acadwrite new "Title" --type essay|report|lab --cite ieee|apa|harvard
acadwrite qa FILE [--genre essay|report|lab] [--section abstract|intro|methods|results|discussion|conclusion] [--json]
                                  # exit 0 pass / 1 warn / 2 fail / 3 insufficient text
acadwrite detect FILE [--json]    # stylistic AI-likeness (revision signal only)
acadwrite humanize FILE [--apply] [-o OUT]
acadwrite guard BEFORE AFTER      # exit 0 clean / 2 a protected span changed or the text degraded
acadwrite citecheck PROJECT [--offline] [--json]
acadwrite bench stats|alarm CORPUS
acadwrite bench bands CORPUS OUT
acadwrite metrics FILE [--json]
```

Every FILE may be .txt, .md or .docx. Bands live in data/bands.json (seed
values from published norms; see research/05). Tests:
`~/.hermes/bin/uvx pytest tests/ -q`.

## The workflow

The Hermes skill `academic-writing` is the single entry point: it drives
research → outline → section-by-section drafting (20 prompt templates) →
adversarial critique → revise → `acadwrite qa` gates → detect + humanize →
proofread → final QA. Load it by asking for any essay/report/lab write-up.

## Honest limits

- Metrics measure style, not truth. Facts and citations are the agent's job
  (source-locking + citation audit), not the toolkit's.
- The detector scores STYLE indicators correlated with LLM prose. It is not
  an authorship verdict: independent benchmarks show real detectors
  misclassify human text at high rates (Liang et al. 2023: 61.3% false
  positives for non-native writers).
- Humanization produces natural, specific, varied prose. That is good
  writing regardless of detectors; it is not a guarantee against any
  particular detector, and using it to disguise undisclosed AI authorship
  in submitted coursework violates PolyU's academic-integrity policy.

## Credits

Research and data files produced by four Hermes subagents (2026-10-28):
writing craft (01-craft.md), prompt engineering (02-prompts.md), quality
metrics (03-metrics.md + freq_10k.txt + awl.txt + awl_families.txt +
metrics.py prototype), AI detection/humanization (04-detection.md +
phrases.json). All sources cited inline in those files.

## Changelog

**2.2.0** — Traditional-Chinese mode (--lang auto|en|zh; zh auto-detected).
Character-based metrics (sentence length in hanzi, punctuation density,
connectives/hedges/進行-作出 nominalisation, 口語-Cantonese markers,
simplified-char ratio, bigram TTR/MTLD), a zh detector (92-phrase cliché
lexicon, 不僅…而且, openers, uniform rhythm, width mixing) with cited
baselines (calibration/zh-norms.md), zh guard spans (《書名》, full-width
numbers/％, 中文 author-year, width-only edits clean), and citecheck that can
finally verify Chinese quotes (hanzi containment, 12-hanzi verbatim runs).
New skill reference chinese-academic.md (書面語繁體 rules, 55 粵語→書面語
pairs, 歐化 rewrites, punctuation, GB/T 7714/footnote citation). 23 zh
integration tests; suite 402 passed / 7 skipped.

**2.1.1** — PolyU ELC/EWR reference added (references/polyu-elc.md): essay and
report section moves, the ten academic-style rules (tentative language, no
you/we, no contractions or rhetorical questions, connector caution), synthesis
(thesis/anti-thesis), APA in-text and bibliography conventions, report tense
table, instruction words, and a pre-submission audit. The skill now records the
style authority at P0, uses a general statement opening at P2, applies ELC
register checks at P5 and runs the PolyU audit at P9 for EWR-assessed work.
T21 audit prompt added. The assignment brief still overrides ELC guidance.

**2.1.0** — first open-corpus calibration review (calibration/REPORT-2026-10-29.md).
The corpus (Europe PMC OA journal prose + PERSUADE 2.0 essays) is not the
target genre, so WARN edges were left unchanged and its percentiles were
recorded as reference data only (data/calibration-reference.json). The one
enabled hard-FAIL edge, mean sentence length, was widened from 26.7 to 40.0
because genuine academic sections exceeded it routinely; 40 remains a
gross-deviation guard. Detector flagged 0/100 genuine documents as high.

**2.0.2** — second review round. Guard: the % unit is captured again, APA
2020a/2020b suffixes are distinct, unspaced [1,2] merges and [3-5] ranges
are canonical, decimal commas are not thousands separators, and digits
inside citations/URLs/DOIs are not counted twice. Detector: scores only the
prose view, so tables, captions, headings and hard wrapping cannot move the
score; bullets no longer activate paragraph CV; spans_total added and the
output contract corrected. qa tolerates partial hand-edited constructs and
detects circular inherits. citecheck cleans DOI wrappers/HTML entities and
emits a JSON envelope on an unreadable ledger. Colon lead-ins of five words
or more stay in the prose view.

**2.0.1** — post-build review fixes. Guard compares protected spans
canonically (0.5/.5, 1,000/1000, 50 %/50%, [1],[2]/[1,2] merge, author-year
punctuation) and catches text loss, while a legitimate added paragraph no
longer trips PADDING. Detector line numbers refer to the source file and
negative parallelism is actually scored. citecheck normalises curly
apostrophes, flags too-short quotes, cleans DOI URLs and reports an
unreadable ledger as exit 3. Malformed .docx XML is a clean exit 2. The gate
tolerates hand-edited band cells and records the detector-insufficient case.
bench candidate tables load through the gate. Skill text matches the tool's
real gate semantics; prompts T19/T20 are indexed; the v1 skill backup moved
to ~/.hermes/skills-backups so it is not discovered as a second skill.

**2.0.0** — quality gate rebuilt around bands.json cells, detector v2,
revision guard, citecheck + .docx, bench harness, skill v2.
