# Published norms, band audit, and recalibration protocol

Status: analysis complete 2026-10-28. Supersedes the band table in `03-metrics.md` §6
for anything used in a verdict. Test suite that encodes this document: `tests/`.

## 0. Headline

The gate has never passed a text because of three independent faults, in this order of size:

1. **Genre-blind bands.** Every band is one hard threshold for every genre. Scored against
   the *published* distribution of the genre it targets, a genuine paper fails the Flesch
   Reading Ease band 42% of the time (full text) and 85% of the time (abstract). The
   abstract genre is categorically outside the whole readability block: at the published
   abstract mean, 5 of 6 indices fail.
2. **Two-tier thresholds collapsed into one.** `03-metrics.md` §6 defines a target band
   *and* hard flags. `qa.py` implements only the target band as FAIL. On the published
   sample, 3 of its 10 FAILs (FKGL, mean length, nominalization) are WARNs under the
   project's own documented rule.
3. **Measurement defects that bias specific rows.** Hedge lexicon recall (2× undercount on
   the published sample), nominalization definition (-al adjectives counted), MTLD
   end-of-text bias (up to 16%), sentence splitter (`p.` matches any word-final p; quotes,
   bullets, tables, equations all mis-segment).

Correlated rows amplify all three: 16 rows carry roughly 6 independent constructs, and the
six readability rows carry **two** degrees of freedom (ASL and ASW; CLI/ARI substitute
characters-per-word). A single long-sentence text therefore produces a block of 4-6 FAILs
that reads as six problems and is one.

## 1. What the gate actually scores

16 rows, not 17: 6 readability, 4 sentence variety, 1 MTLD, 1 HD-D, 3 register, 1 cohesion.
The 17th decision input is the AI-style detector band, which can force exit code 2 on its
own (`det_fail`), so a metrics-clean text can still HARD FAIL.

Measured matrix (7 in-repo samples, `tests/golden/*.json`):

| Row | abstract 300w | academic 1080w | plain 87w | ai 141w | ai_hum 136w | human 181w | converged 288w |
|---|---|---|---|---|---|---|---|
| FRE | 24.9 F | 17.5 F | 80.5 F | 6.5 F | 15.1 F | 55.1 F | 39.0 P |
| FKGL | 13.9 P | 17.4 F | 5.1 F | 15.9 W | 14.5 W | 9.7 F | 12.6 W |
| Fog | 16.9 W | 20.8 F | 6.4 F | 21.0 F | 19.3 F | 11.0 F | 15.0 P |
| SMOG | 15.4 W | 18.3 F | 6.9 F | 16.4 F | 15.5 W | 11.4 F | 14.2 P |
| CLI | 17.2 F | 17.3 F | 8.7 F | 20.2 F | 18.6 F | 13.1 P | 14.6 W |
| ARI | 14.8 W | 19.2 F | 6.3 F | 16.2 F | 14.7 W | 11.4 P | 13.8 P |
| mean ASL | 16.7 F | 26.3 F | 12.4 F | 14.1 F | 13.6 F | 16.5 F | 19.2 W |
| SD | 7.3 F | 13.9 P | 2.5 F | 5.4 F | 4.6 F | 7.7 F | 10.1 P |
| CV | 0.44 W | 0.53 W | 0.20 F | 0.39 W | 0.34 F | 0.47 P | 0.52 W |
| %>30w | 11.1 P | 26.8 F | 0 P | 0 P | 0 P | 9.1 P | 6.7 P |
| MTLD | 58.9 F | 87.8 P | n/a | 168.7 F | 161.8 F | 199.4 F | 242.2 F |
| HD-D | 34.7 W | 35.7 W | 36.8 W | 37.5 W | 37.4 W | 37.6 W | 37.9 W |
| AWL% | 20.3 F | 11.5 W | 4.6 F | 19.9 F | 19.1 F | 11.1 W | 12.2 F |
| hedges | 6.7 F | 4.6 F | 46.0 F | 7.1 F | 7.4 F | 0.0 F | 10.4 W |
| nominal | 83.3 W | 99.1 F | 11.5 F | 156.0 F | 147.1 F | 27.6 F | 55.6 P |
| transitions | 5.6 F | 24.4 P | 0 F | 40.0 F | 40.0 F | 9.1 F | 20.0 W |

Every sample exits 2. HD-D is WARN on 7/7 (permanent amber). MTLD passes 1/7.
Pass rates: FRE 1/7, mean ASL 0/7, hedges 0/7.

## 2. Published norms, by genre

### 2.1 Readability (the only rows with hard published numbers)

Yeung, Goto & Leung 2018, *Readability of the 100 most-cited neuroimaging papers*,
Frontiers in Human Neuroscience 12:308 — mean (SD):

| Index | Abstracts (194 w) | Full texts (5,780 w) |
|---|---|---|
| ARI | 16.77 (3.68) | 15.04 (1.37) |
| Coleman-Liau | 15.89 (2.45) | 13.24 (1.49) |
| Flesch-Kincaid | 16.92 (3.02) | 13.83 (1.70) |
| Gunning Fog | 18.98 (3.34) | 15.84 (1.85) |
| SMOG | 17.19 (2.34) | 15.04 (1.37) |
| AGL (mean of 5) | 17.15 (2.81) | 14.22 (1.66) |
| FRE | 15.70 (14.11) | 32.11 (8.56) |
| words/sentence | 23.56 (5.83) | 20.31 (2.74) |

Two facts follow directly:

- **Abstracts are harder than the band set allows, by a lot.** FRE 15.70 with SD 14.11 means
  the 30-50 band admits ~15% of abstracts.
- **FRE is nearly uninformative for abstracts**: SD 14.11 on a 0-100 scale.

Probability a genuine paper falls outside each current band (normal approximation on the
published mean/SD):

| Index | Abstracts | Full text |
|---|---|---|
| FRE | 85% | 42% |
| FKGL | 67% | 24% |
| Fog | 63% | 14% |
| SMOG | 71% | 25% |
| CLI | 49% | 5% |
| ARI | 62% | 24% |
| **mean** | **66%** | **22%** |

Band width measured in genre SDs (a band needs >= 3.3 SD for a 10% two-sided deviation
rate at n large; 3.9 SD for 5%):

| Band | abstract SDs | full-text SDs |
|---|---|---|
| FRE (20 wide) | 1.42 | 2.34 |
| FKGL (4 wide) | 1.32 | 2.35 |
| Fog (6) | 1.80 | 3.24 |
| SMOG (4) | 1.71 | 2.92 |
| CLI (6) | 2.45 | 4.03 |
| ARI (6) | 1.63 | 4.38 |

So: CLI/ARI/Fog are adequately wide for full text; **FRE and FKGL are too narrow even for
the genre they were derived from**, because they were set at the mean +/- ~1-2 points of
the mean, not at a percentile.

Also: Li (2023, *J. Quantitative Linguistics*) finds RA abstracts contain significantly
more long sentences and clauses than the article body — the opposite of a single ASL band.

### 2.2 Sentence variety

- Mean ASL: full text 20.31 (2.74), abstract 23.56 (5.83) — Yeung 2018.
- Education research articles: 24.7 words/sentence, Discussion 26.24 (Garner 2000).
- Oxford guidance: 15-20 words/sentence for academic prose.
- Within-text SD: Coh-Metrix `DESSLd` 10.23 (high-rated) vs 10.62 (low-rated) secondary
  argumentative essays (Tate et al. 2024). SD does not discriminate quality.
- **No published norm exists** for sentence-length CV, nor for "% sentences > 30 words".
  Both current rows are `[derived]` and are not independent of mean and SD: CV = SD/mean,
  and the share above a fixed cut follows from mean and SD under any right-skewed shape.

Internal inconsistency, computed on a lognormal fit (which reproduces our samples:
mean 26.3, CV 0.53 predicts 30% > 30 words, observed 26.8%):

| mean | CV | SD | P(>30 words) | all four constraints |
|---|---|---|---|---|
| 18 | 0.40 | 7.2 | 6.4% | fails SD>=8 |
| 20 | 0.40 | 8.0 | 10.7% | ok |
| 21 | 0.50 | 10.5 | 16.1% | fails <=15% |
| 22 | 0.40 | 8.8 | 15.9% | fails <=15% |
| 25 | 0.40 | 10.0 | 25.3% | fails <=15% |

Only 12 of 32 (mean, CV) cells satisfy all four rows; feasible means are 18-21. The band
`18-25` therefore contains a region (22-25) in which its own CV and %>30 rows cannot be
satisfied. The four rows are three constraints, one of them duplicated.

### 2.3 Lexical diversity

- MTLD usability: Koizumi 2012 — usable above 100 tokens, 26.9-30.4 across 50-200 tokens
  (i.e. it *is* still length-sensitive in the short range); recommends >= 200 words.
- Reported MTLD values: "typically 70-120" (Gonzalez 2021, VLI); student essays 66.56 vs
  ChatGPT 118 in the same study (Frontiers in Education 2025). So MTLD separates *register
  and corpus*, not quality: our 7 texts span 59-242 with no quality ordering.
- HD-D: McCarthy & Jarvis 2007; equivalent to D above ~50 tokens (Fergadiotis et al. 2013).
  Our 7 texts span 34.7-37.9 on a 0-42 scale — a 3.2-point spread across registers from
  plain prose to AI text. The band 32-38 has no discriminative power on this corpus.

**No published genre-conditioned band exists for either.** Any band must be empirical, and
must be conditioned on text length (MTLD) or demoted to informational (HD-D).

Implementation bias found: `metrics.mtld` closes the final factor early, so it reports
58.86 where the published algorithm gives 60.00 (abstract), 87.83 vs 91.27 (academic),
242.24 vs 288.00 (converged). The bias is text-end dependent (0-16%), so it cannot be
absorbed by shifting the band.

### 2.4 Register

**AWL coverage.** Coxhead 2000: 10.0% of academic written corpus, 1.4% non-academic,
4-5% academic spoken. Independent corpora: 8.76% doctoral theses; 12.82% environmental
science papers; 5-11% academic test papers (TEAP 7.71, CET-6 7.44). Our own published
abstract measures 20.3%. So 7-12% is a full-text/essay band, not a universal one.

**Hedges per 1,000 words** — Hyland 1998, *Text* 18(3), Table 3 (56 research articles,
per 1,000 words; boosters in the second column):

| Discipline | hedges | boosters |
|---|---|---|
| Marketing | 20.0 | 7.1 |
| Philosophy | 18.5 | 9.7 |
| Applied Linguistics | 18.0 | 6.2 |
| Sociology | 13.3 | 4.6 |
| Biology | 13.6 | 3.9 |
| Mechanical Engineering | 9.6 | 5.0 |
| Physics | 9.6 | 6.0 |
| Electrical Engineering | 8.2 | 3.2 |

The 10-25 band fails at the **mean** of three of the four hard-discipline cells. STEM is
the gate's declared target. Our published sample scores 4.63 with the current lexicon and
9.26 once bare epistemic verbs are counted — i.e. it sits exactly at the Physics/EE rate,
and the band's lower bound (10) is above the discipline mean (8.2-9.6).

**Nominalizations per 1,000 words**: 92 in academic papers vs 56 elsewhere (Al-Adeimi 2017,
summarising Biber-style counts); 117-136 in applied-linguistics RA abstracts (Sarani &
Talati-Baghsiahi 2015); rising across the 20th century in science writing (Biber & Gray
2010); higher in high-rated than low-rated L2 undergraduate writing (Bychkovska & Lee 2023).

Current band 40-90 has its **ceiling below the published rate for research-article prose**
(92-136). Meanwhile our own definitional spread is 69.4 (strict suffixes) vs 99.1 (wide set
including -al) on the same 1,080-word text — a 43% spread, wider than the band itself
(40-90 is +/-38% around 65). A band narrower than its own definitional uncertainty cannot be
calibrated; the definition has to be fixed first.

**Passive**: ~30% of clauses in science RAs, Methods highest (Parkinson 2025). Not scored by
the gate at all, although `03-metrics.md` has a per-section table.

### 2.5 Cohesion

- Transition-bearing sentence share: **no published norm**. Closest published anchors are
  Coh-Metrix connective incidences (per 1,000 words, secondary essays): additive 47.99/41.96,
  adversative 19.88/12.66, logical 40.61/35.22 (Tate et al. 2024) — these count *all*
  connectives, including and/but/because, which the gate's marker list only counts when
  sentence-initial.
- Observed spread in our texts: 0% (plain), 5.6% (structured abstract), 24.4% (RA intro),
  40% (AI text). The band 20-35% is an intro-prose band. Structured abstracts and methods
  sections legitimately sit at 0-10%; AI-style texts over-signpost at 40%+ — this row is
  the one that behaves as intended, but only for discussion/intro sections.

### 2.6 Where no published norm exists

CV, "% sentences > 30 words", MTLD band, HD-D band, transition share, AWL coverage in
abstracts, and every lab-report cell. That is 5 of 16 rows with no anchor and 4 more with a
published *mean* but no published *band*. Only the six readability rows have published
means **and** SDs — and those are for research articles, not for the genres in use.

## 3. Band-by-band verdict

F = band wrong (placement/width), G = genre mismatch (band is fine for its source genre),
M = measurement defect (band cannot be evaluated yet), O = band is fine, keep.

| Row | Verdict | Evidence |
|---|---|---|
| FRE 30-50 | F+G | 42% of genuine full texts fail; 85% of abstracts; incompatible with mean ASL >= 18 above ASW 1.874 |
| FKGL 12-16 | F (width) + G | 2.35 SD wide for full text; 24% fail at the mean; abstracts 67% |
| Fog 12-18 | O for full text, G for abstract | 3.24 SD wide; 14% full text, 63% abstract |
| SMOG 12-16 | F (width) + G | 2.92 SD; 25% full text, 71% abstract |
| CLI 10-16 | O for full text, G for abstract | 4.03 SD; 5% full text, 49% abstract |
| ARI 10-16 | F (upper edge) + G | 24% full text (upper edge at +0.70 SD), 62% abstract |
| mean ASL 18-25 | F+G | abstracts 23.56 +/- 5.83; education RAs 24.7; lab reports run shorter than 18. Band should be per genre: full text 16-25, abstract 18-30, lab report empirical |
| SD >= 8 | F (weak anchor) | only published within-text SD is 10.2-10.6 for secondary essays; one-sided >= 8 fails 5/7 texts, including two human ones |
| CV 0.40-0.55 | F (redundant) | = SD/mean; adds no information but creates infeasibility with mean 22-25 |
| %>30 words <=15 | F (redundant) | follows from mean+SD; fails the RA sample that the mean band already fails |
| MTLD 70-110 | F + M | 1/7 pass; published student essays 66.6, AI 118; implementation bias 0-16%; length-dependent |
| HD-D 32-38 | F (decision rule) | 7/7 WARN; range 34.7-37.9 across all registers; band not wrong, the 10% WARN margin is |
| AWL 7-12 | F (upper edge) + G | published 8.8-12.8% for theses/papers, 20.3% for our abstract; upper edge 12 excludes abstracts |
| hedges 10-25 | F (lower edge) + M | hard-discipline means 8.2-9.6; lexicon recall 2x undercount; 0/7 in band |
| nominal 40-90 | F (ceiling) + M | published RA 92-136; -al adjectives inflate; definitional spread 43% |
| transitions 20-35 | G | abstracts 5.6%, methods 0%, intro 24.4%, AI 40%: section-conditioned, not document-wide |

## 4. Recalibration protocol

### Stage 0 — make the numbers measurable (blocking, ~1 day)

No band can be calibrated while the metric's error is the same size as the band.

1. Splitter: drop bare `p.`/`pp.` from ABBREV and match abbreviations case-insensitively with
   a word boundary; split *after* closing quotes/brackets (fixed-width lookbehind cannot do
   it — match the quote into the separator instead); drop bullet markers, table rows
   (pipe/tab density), headings (short line, no terminator, no verb) and equation fragments
   (`[A-Z] = [A-Za-z0-9 ]+\.`) before counting.
2. Hedge lexicon: count single-word epistemic verbs/adverbs (suggest, indicate, appear, seem,
   propose, estimate, approximately, roughly, about, likely, possible) and subtract phrase
   spans before counting bare modals. Acceptance: published sample moves 4.63 -> 9.26 +/- 0.2.
3. Nominalization: one definition only. Recommended: strict suffixes
   (-tion/-sion/-ment/-ity/-ness/-ance/-ence/-ism) plus a 200-word exception list for -al
   nouns (proposal, arrival, approval) and no -al adjectives.
4. MTLD: test the threshold *before* the end-of-text branch; add the analytic test
   `MTLD(200 identical tokens) == 10.0`.
5. Input states: `INSUFFICIENT` (< 100 words or < 5 sentences) and `PARSE_ERROR` (wordless
   text) instead of 10-13 FAILs. Exit codes 0/1/2 reserved for real verdicts; 3 = cannot
   evaluate; 4 = bad input (missing/unreadable file).
6. Band metadata: every band carries `provenance` (published | derived | empirical),
   `cell` (genre/section), `n`, `statistic` (mean+SD or percentile), `version`.

Acceptance: the xfail markers in `tests/test_sentences.py`, `test_register.py`,
`test_diversity.py`, `test_cli.py` all turn green.

### Stage 1 — construct map

Collapse to scored constructs and demote the rest to information:

| Construct | Scored rows | Rows demoted to informational |
|---|---|---|
| Readability | FRE, AGL (mean of 5 grade indices) | FKGL, Fog, SMOG, CLI, ARI (kept as a small-multiples table) |
| Sentence structure | mean ASL, SD | CV, %>30 (both derived) |
| Lexical diversity | none (see below) | MTLD, HD-D |
| Register | none by default; hedges + nominalization in "register-formal" mode | AWL, passive |
| Cohesion | transition share (section-conditioned) | adjacent overlap |
| Style detector | separate verdict, separate exit bit | - |

Result: 8 scored rows instead of 16, and no row that is a deterministic function of another.

### Stage 2 — reference corpus

Cells = genre x section: `lab_report`, `essay_argumentative`, `abstract`, `intro`,
`methods`, `discussion`, `results`. Minimum 30 documents per cell (60 for percentile
stability), human-written only, same tokenizer version. Manifest records: sha256 per
document, genre, section, word count, ASW, per-row metric values, collection date, and the
code hash. Store AI-generated text in a separate `fixtures/ai/` tree used only for
discrimination testing.

Published numbers can seed the cells that have them (readability full text/abstract from
Yeung 2018), but only as a prior: our tokenizer and syllable heuristic are ours, and the
0.10 ASW difference we measured against their implied ASW is enough to move FRE by 8 points.

### Stage 3 — estimation

- Robust location/scale per cell: median and MAD, or mean/SD after a 2% trim.
- Length: model MTLD (and any other index whose value depends on N) as
  `metric ~ f(log N)` by quantile regression within cell; never compare MTLD across a
  10x length range.
- Uncertainty: 1,000 bootstrap resamples per cell -> CI on each percentile. A band edge
  must not move more than 1 SE between adjacent resamples, or the cell needs more data.

### Stage 4 — band derivation

- PASS = [q10, q90] of the cell; WARN = [q05, q10) U (q90, q95]; FAIL = outside [q05, q95].
  Under a normal reference this is +/- 1.645 SD (10% deviance) and +/- 1.96 SD (5%).
- Enforce width >= 3.3 SD_cell. If the resulting band is narrower than the metric's
  test-retest spread (re-run with a perturbed tokenizer, 200 random typo/format edits),
  demote the row to informational (ICC < 0.7 rule).
- Rows without a published anchor need n >= 30 in the cell; otherwise they stay
  `[uncalibrated]` and cannot produce a FAIL.

### Stage 5 — decision rule

Do not count rows. Count constructs:

- FAIL the document iff >= 2 construct families FAIL, or any row is beyond q01/q99
  (gross outlier), or the detector is high/very high.
- WARN iff exactly 1 family FAILs or >= 2 rows WARN.
- PASS otherwise.

With 6 families at a 5% per-family error rate, P(>= 2 families fail) = 3.3%; at 10% it is
11.5%. Pick the per-family rate to hit the document-level target (5%), then verify on
held-out data. The alternative (any FAIL => FAIL) has an expected 1.35 failures per genuine
paper *from the readability block alone* even with perfectly centered bands, so it cannot
meet a 5% target at 16 rows.

### Stage 6 — validation (all on held-out authors, not held-out documents)

| Check | Target |
|---|---|
| False-alarm rate on genuine in-genre text | <= 5% hard fail, <= 15% warn |
| Per-band FAIL rate | <= 10% |
| Discrimination, human vs machine-degraded fixture | AUROC >= 0.75 |
| Test-retest under tokenizer perturbation | verdict agrees >= 90% |
| Actionability | 100% of FAILs map to a named edit |
| Stability | band edge moves < 1 SE under bootstrap |

### Stage 7 — freeze and govern

`data/bands.json` holds the table with provenance and the manifest hash. `tests/test_bands.py`
freezes it (AST comparison), so any band edit fails the suite until the test and the manifest
are updated together. Every recalibration PR must paste the before/after false-alarm rate on
the frozen corpus. Bands expire: a cell older than 12 months or 100 documents is re-fit.

### Voice / register mode

Rather than a prose list of 5 exemptions in the skill, make it data: for the `lab_report`
cell, `register` rows are reported as "profile vs target genre" and never enter the verdict.
The current hand-written exemption list is internally inconsistent - it exempts FKGL while
still requiring FRE and Fog, which are the same latent quantity (the student sample fails
FRE 55.1, FKGL 9.7, Fog 11.0 and SMOG 11.4 together).

## 5. Test suite (implemented)

`tests/`, pytest, stdlib only, no network. Runs via `uv run --with pytest pytest` or any
environment with pytest installed.

| File | What it pins |
|---|---|
| `conftest.py` | path/fixture contract, sample parametrisation, corpus skip |
| `test_metrics_units.py` | closed-form identities for all six indices; exact coefficient deltas; scale invariance; six rows have two degrees of freedom; token-weighted syllable accuracy >= 0.95 against a frozen CMUdict extract (771 types, 96.3% coverage) |
| `test_sentences.py` | 22-case segmentation table over lab-report constructs (decimals, e.g., et al., Fig., p<.05, DOIs, URLs, numbered lists, bullets, tables, equations, quotes, ellipses, initials, word-final `p`) |
| `test_diversity.py` | HD-D vs exact hypergeometric oracle (math.comb); MTLD vs a transcription of the published algorithm; analytic `MTLD(one type x200) == 10`; bounds; 5k-token performance budget |
| `test_register.py` | AWL list hygiene and inflection coverage; family_match derivations; hedge double counting and recall; -al adjectives; passive false positive; voice connectors invisible to the transitions metric |
| `test_bands.py` | band table frozen via AST; row schema; `_band` boundary semantics; verdict/exit consistency; published full-text vector passes; published abstract vector fails; FRE reachability vs ASW; "gate can pass"; "no permanently amber band" |
| `test_cli.py` | subprocess contract: exit codes, JSON key set, JSON has no NaN/Infinity, determinism, render completeness, missing/non-UTF8/empty files, short-text floor |
| `test_golden.py` | frozen metric + verdict snapshots per sample; per-key diff on drift; `ACADWRITE_UPDATE_GOLDEN=1` to re-freeze deliberately |
| `test_calibration.py` | corpus manifest, false-alarm budget, per-band budget, every band has a non-trivial outcome mix, one band set per genre (skipped without `ACADWRITE_CORPUS`) |

Current state: **229 passed, 42 xfailed, 7 skipped** (271 collected). The 42 xfails are the defect
backlog, each with a reason string, and `xfail_strict = true` means fixing one without
removing its marker fails the suite - the backlog cannot rot silently.

The three tests that matter most:

1. `test_gate_can_pass` (7 params) - asserts exit 0 on every sample. It is xfail today.
   When recalibration works, these show as XPASS; that is the green light.
2. `test_no_band_is_permanently_amber` - catches HD-D-style rows that are always WARN.
3. `test_false_alarm_rate_on_genuine_human_texts` - the regression that prevents a return to
   "never passes": <= 5% hard fails on a held-out human corpus.

CI wiring: fast suite (all but `calibration`) on every edit; `pytest -m calibration` nightly
with the corpus mounted; golden snapshots regenerated only together with a band-manifest bump.

## 6. Sources

- Yeung AWK, Goto TK, Leung WK (2018). Readability of the 100 most-cited neuroimaging papers. Front Hum Neurosci 12:308. https://pmc.ncbi.nlm.nih.gov/articles/PMC6104455 (Table 2 verified 2026-10-28)
- Li Y (2023). Effects of word limit on sentence length and clause length in academic journal article abstracts. J Quant Linguist. https://doi.org/10.1080/09296174.2023.2263249
- Garner (2000) / sentence length in education research articles: https://www.researchgate.net/publication/335680473
- Oxford Academic Writing Hub, sentence length: https://lifelong-learning.ox.ac.uk/sentence-length
- Tate T et al. (2024). Linguistic features of secondary school writing. Written Communication 41(3). https://escholarship.org/content/qt1qg5529f/qt1qg5529f.pdf
- Koizumi R (2012). Effects of text length on lexical diversity measures. System. http://www.vli-journal.org/issues/01.1/issue01.1.10.pdf
- Gonzalez M (2021). Profiling lexical diversity in college-level writing. VLI 6(1). https://vli-journal.org/wp/wp-content/uploads/2021/08/VLI_6_1_5_gonzalez.pdf
- Frontiers in Education (2025). Lexical diversity, syntactic complexity, readability: ChatGPT vs L2 student essays. https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2025.1616935/full
- McCarthy PM, Jarvis S (2007, 2010); Fergadiotis G et al. (2013). https://talkbank.org/aphasia/publications/2013/Fergadiotis13.pdf
- Bestgen Y (2023). Measuring lexical diversity in texts: the twofold length problem. https://arxiv.org/pdf/2307.04626
- Coxhead A (2000). The Academic Word List. https://www.eapfoundation.com/vocab/academic/awllists
- AWL in doctoral theses, 8.76%: https://ccsenet.org/journal/index.php/ijel/article/view/71583
- AWL in a financial/environmental corpus, 12.82%: https://www.sciencedirect.com/science/article/abs/pii/S0346251X10000837
- Hyland K (1998). Boosting, hedging and the negotiation of academic knowledge. Text 18(3) 349-382, Table 3. https://jolantasinkuniene.wordpress.com/wp-content/uploads/2014/03/hyland-boosting-hedging-and-the-negotiation-of-academic-knowledge-1998.pdf
- Hyland K (2005). Prudence, precision and politeness: hedges in academic writing. https://turia.uv.es/index.php/qfilologia/en/article/download/5083/4877/16332
- Al-Adeimi S (2017). From persuade to persuasion: comparing nominalizations. https://dash.harvard.edu (92 vs 56 per 1,000)
- Sarani & Talati-Baghsiahi (2015), nominalization 117-136 per 1,000 in RA abstracts: https://ijals.usb.ac.ir/article_2678.html
- Biber D, Gray B (2010). Challenging stereotypes about academic writing. https://jan.ucc.nau.edu/~biber/Biber/Biber_Gray_2010.pdf
- Bychkovska T, Lee JJ (2023). Nominalization in high- and low-rated L2 undergraduate writing.
- Parkinson J (2025) / Alvin et al. (JCOM) on passive voice ~30% of clauses: https://jcom.sissa.it/article/494
- CMUdict (cmusphinx/cmudict) used for the syllable-accuracy fixture.
