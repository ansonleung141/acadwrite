# Chinese mode (zh-Hant) — plan and status

Goal: extend the ONE academic-writing system with a Traditional-Chinese
measurement layer. Not a separate system: the workflow (P0–P9), scaffold,
claims ledger, .docx transport, guard structure, bench harness and skill
packaging are language-neutral and reused as-is.

## Architecture

- `acadwrite/zh.py` — character primitives: language detection, sentence
  split on 。！？…, hanzi/字數 counting, character bigrams, prose view,
  punctuation stats (full/half width, comma ratio), width normalisation,
  《書名》 spans, simplified-char ratio, lexicon loaders.
- `acadwrite/metrics.py` — zh branch in `analyse(lang="auto")`: sentence
  length in hanzi (mean/SD/CV/% >60), punctuation density, connectives and
  hedges per 1000 hanzi, nominalisation proxies (進行/作出＋名詞, 「的」
  density), 口語/Cantonese markers per 1000, bigram TTR/MTLD (INFO).
  English readability formulas are NOT computed for zh text.
- `acadwrite/detect.py` — zh features vs `data/detector_baselines_zh.json`:
  cliché-phrase density (severity-weighted, per 150 hanzi), 不僅…而且
  negative parallelism, repetitive openers, sentence-initial connective %,
  uniform rhythm (low CV), 口語 markers, simplified ratio, width mixing,
  em-dash density.
- `acadwrite/guard.py` — zh spans: 《書名》, full-width digits/％/年 (width-
  normalised keys), ［1］/[1] citations, numbers, DOI/URL/code; drift on
  字數 growth + bigram TTR.
- `acadwrite/citecheck.py` — hanzi quote matching by character containment
  (≥6 hanzi), 12-hanZI verbatim runs; Latin path unchanged.
- `acadwrite/qa.py` — zh cells from `data/bands_zh_seed.json`
  (zh_essay_fulltext, zh_report_fulltext); verdict rule identical.
- CLI: `--lang auto|en|zh` on qa/metrics/detect/guard; citecheck and bench
  auto-detect per document.
- `skill/references/chinese-academic.md` — 書面語繁體 rules, 起承轉合,
  論點論據論證, 歐化句式/口語化修正, Cantonese→書面語 table, GB/T 7714
  vs APA-Chinese citation, PolyU CLC definition; zh prompt variants.

## Phases

1. **Foundation (this commit)** — zh.py primitives, Chinese fixtures
   (sample_zh_academic, test_zh_ai, test_zh_spoken), core tests, this plan.
2. **Research data** (subagents) — style reference + lexicons
   (phrases_zh.json, spoken_zh.json, connectives_zh.json, hedges_zh.json,
   simplified_chars.txt, translationese.json) and norms + seed bands
   (bands_zh_seed.json, detector_baselines_zh.json). Files land in
   ~/.hermes/cache/scratch/zh-layer/; review, then copy into data/.
3. **Integration** — wire zh branches into metrics/detect/guard/citecheck/qa
   + CLI flag; add tests (zh metrics, zh detector bands, zh guard spans, zh
   citecheck, qa zh cells); fixtures must produce: sample_zh_academic →
   PASS/WARN not INSUFFICIENT; test_zh_ai → detector high; test_zh_spoken →
   spoken markers FAIL/WARN; fabricated zh quote → citecheck FAIL.
4. **Skill + prompts** — chinese-academic.md reference, zh drafting/critique
   prompt variants, SKILL.md language routing (default en; zh for
   CHC1CM15P/CRCW-style work; 書面語繁體 only, never spoken Cantonese).
5. **Calibration** — zh corpus: the author's CHC1CM15P past papers + open-access
   Chinese journal articles (≥30 per cell) → `bench` zh cells; tighten
   bands after review.

## Status

- [x] Phase 1 — zh.py, fixtures, tests
- [x] Phase 2 — research files received and reviewed (14 plain connectives
      removed from phrases_zh so the dictionary and transitions feature never
      double-count; nominalisation warn floor relaxed to 0 — 進行-free prose
      is economical, not defective)
- [x] Phase 3 — integration: metrics/qa/detect/guard/citecheck zh paths,
      --lang flag, 23 integration tests (v2.2.0)
- [x] Phase 4 — skill: chinese-academic.md reference + language routing in
      SKILL.md (zh prompt variants in prompts.md deferred)
- [ ] Phase 5 — calibration corpus (the author's CHC1CM15P papers + open Chinese
      journals; ≥30 per cell)
