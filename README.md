# acadwrite — Academic Writing System for Hermes Agent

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
acadwrite bench stats|bands|alarm CORPUS [OUT]
acadwrite metrics FILE [--json]
```

Every FILE may be .txt, .md or .docx. Bands live in data/bands.json (seed
values from published norms; see research/05). Tests:
`~/.hermes/bin/uvx pytest tests/ -q`.

## The workflow

The Hermes skill `academic-writing` is the single entry point: it drives
research → outline → section-by-section drafting (18 prompt templates) →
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
