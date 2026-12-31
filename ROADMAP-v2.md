# acadwrite v2 — Evaluation, Research Synthesis, Update Plan, Test Plan

Status: 2026-10-28. Based on (a) local code review + baseline runs of the v1.0 CLI
on the full samples/ corpus, (b) four online research strands (A: competitive
landscape, ~46 sources; B: detection science 2024-2026, 30 cited works; C:
writing-pipeline evidence, 30+ cited works; D: published metric norms + test
suite design, 30+ sources), preserved verbatim in `research/06..08` and
`research/05-norms-and-recalibration.md`. A working pytest suite encoding all
of this already exists at `tests/` (229 passed / 42 xfailed defects / 7 skipped,
verified 2026-10-28 via `uvx pytest tests/`).

**Shipped (2026-10-29):** v2.0.0 built by executing tasks/TASK-01..07, then
v2.0.1, v2.0.2 (two independent review rounds) and v2.1.0 (first open-corpus
calibration review) — 362 tests, tags v2.0.0 … v2.1.0. The calibration corpus
(Europe PMC OA journal prose + PERSUADE 2.0) was not the target genre, so WARN
edges were left unchanged and its statistics recorded as reference data; the
mean-sentence-length hard-FAIL edge was widened to 40 as a gross-deviation
guard. Remaining author-only work: an **undergraduate coursework corpus** (≥30
documents per cell) to set WARN edges properly, voice calibration from his own
writing, and the first real end-to-end coursework run.

---

## 1. Executive verdict

**Is the system good?** The *architecture* is genuinely differentiated and mostly
evidence-aligned. The *measurement layer* is broken in ways that make it worse
than nothing until fixed: **the QA gate has never issued a PASS** — every text in
our own corpus fails it, including the published academic sample (10/17 rows
FAIL), the genuine human sample (11 FAILs) and the "converged" sample it was
calibrated around (2 FAILs). A gate that always fails trains its user to ignore
it or constantly override it.

**What nobody else has (keep and double down):**
1. Process-gated drafting — no commercial product gates a *drafting process*
   (intake brief → source-locked notes → outline sign-off → adversarial critique
   → revision → per-section gates). Paperpal's Preflight is a checklist on a
   finished manuscript; Grammarly Authorship is process *evidence*, not process
   *control*. Our nearest real competitor is a well-organised checklist.
2. Pure-Python-stdlib, fully local, private, free — Writefull is $150/yr cloud,
   Paperpal $25/mo cloud; LanguageTool is the only other self-hostable option
   and it has no academic pipeline or quality bands.
3. Explicit, honest framing of the AI-style detector as a *style indicator*, not
   an authorship verdict — this matches 2026 detection science better than most
   vendor marketing (Nature's July 2026 survey: only 3 of 16 detectors performed
   well on both AI and human text).

**What is broken or missing (the update must fix):**
- Genre-blind, mathematically infeasible, never-validated metric bands; 16 rows
  carry ~6 constructs; a decision rule that guarantees alarm fatigue.
- Uncalibrated, GPT-3.5-era, double-counting detector internals with a coverage
  bug that biases *against* technical/STEM text (our own genre).
- No mechanics engine (grammar — the #1 gap for an L2 writer), no citation
  validation, no .docx I/O, no per-genre bands, no provenance/disclosure output.
- Workflow overload: context pin exceeds model constraint budgets; 18 templates
  with no ablation evidence; citation "audit by prompt" when models demonstrably
  defend fabricated citations; a humanize stage that the evidence says degrades
  prose (measured padding + register flattening) while carrying misconduct risk.
- Voice profile built from n=1 rewrite pair; the 7-passage calibration batch was
  designed but never filled in.

---

## 2. System inventory and measured baseline

| Component | State | Evidence |
|---|---|---|
| Skill workflow P0-P9 | Working; design good; over-staged and unmeasured | Local review + strand C |
| `acadwrite metrics` | Formulas correct (re-derived to 1e-9 in tests); syllable heuristic 96.7% accurate vs CMUdict | tests/ suite |
| `acadwrite detect` | Direction correct: AI sample 68 HIGH / human 14 LOW / converged 8 LOW / phrase-swapped-only 35 MODERATE; internals need rebuild | baseline run 2026-10-28 |
| `acadwrite qa` | **Never passes.** Published academic 1110w → 10 FAIL/3 WARN/exit 2. Human 184w → 11 FAIL. Converged 294w → 2 FAIL (MTLD 242 vs ≤110; AWL 12.2 vs ≤12) | baseline run 2026-10-28 |
| `acadwrite humanize` | Brief is fine; `--apply` swaps alone got AI sample 68→35 only, matching our own warning | baseline run |
| `acadwrite new` scaffold | Works; but the gate ignores the genre the scaffold encodes | local review |
| Voice profile | 12 rules from 1 rewrite pair; batch-01 7 passages, 0 filled | calibration/ |
| Tests | **229 passed / 42 xfail (documented defects) / 7 skip / 5.2s** — built by strand D, verified via `uvx pytest tests/` | verification run |
| Version control | None — not a git repo | local check |

---

## 3. Local analysis findings (verified defects)

3.1 **The gate cannot pass, by construction.** Three independent faults, sized
by strand D: (i) genre-blind bands — against the published distribution of the
target genre itself (Yeung et al. 2018, n=100 most-cited papers), a genuine
paper hard-fails 4-6 readability rows ~half the time; at the published abstract
mean, 5 of 6 indices fail; (ii) two-tier design collapsed — `03-metrics.md` §6
defines target bands AND hard flags; `qa.py` implements only the target band as
FAIL (3 of the published sample's 10 FAILs are WARNs under our own documented
rule); (iii) measurement defects biasing specific rows (below).

3.2 **Exact infeasibility, not bad luck.** FRE ≥ 30 with mean sentence length
≥ 18 forces average syllables/word ≤ 1.874; published academic ASW is
1.82 (full text) and ~1.98 (abstracts); our published sample measures 1.922, at
which FRE ≥ 30 requires ASL ≤ 14.0 — below the 18-word floor. Fog ≤ 18 caps
ASL at 18.33 for that text: a 0.33-word corridor between "too short" and
"Fog too high". The band set is jointly unsatisfiable on real academic prose.

3.3 **Bands contradict published norms.** Hedges: Hyland (1998) found
Electrical Engineering 8.2, Physics 9.6, Mechanical Engineering 9.6 per 1000
words — three of four hard-discipline means sit BELOW our floor of 10.
Nominalizations: published academic rate 92/1000 (Al-Adeimi 2017), 117-136 in
applied-linguistics abstracts — our ceiling is 90. AWL 7-12%: published
abstracts run 12.8-20.3%; the upper edge excludes abstracts. MTLD 70-110: no
genre-conditioned norm exists at all; ours span 59-242 across 7 texts with no
quality ordering; one study had ChatGPT at 118 vs L2-student essays at 66.6.

3.4 **Correlated double-counting.** The six readability formulas are affine in
(ASL, ASW) or (chars/word, ASL) — two degrees of freedom emitting six rows.
Property test proves it: sentence-wise duplication leaves all six indices
unchanged to 1e-6. With perfectly centred bands the readability block alone
yields an expected 1.35 failures per genuine paper, arriving in blocks; the
10% WARN margin adds another 2.22 expected WARNs. 16 rows ≈ 6 constructs.

3.5 **Measurement defects (the 42 xfails are the backlog).**
- Sentence splitter: bare `p.` in ABBREV matches any word ending in "p"
  (up., group., step.) → sentence boundary lost; closing quotes/brackets block
  splits; bullets, tables, headings, equations all mis-segmented.
- Hedge lexicon: misses bare epistemic verbs (indicate, suggest, appear…) —
  2× undercount (4.63 → 9.26 per 1000 on the published sample once fixed).
- Nominalization: counts -al adjectives; two definitions differ 43% on the
  same text.
- MTLD: closes its last factor early → reads 0-16% low; oracle case
  MTLD(200 identical tokens) should be exactly 10.0, returns 9.003.
- AWL `family_match` is broken (conclusion ≠ conclude); qa.py accidentally
  avoids it by using the exact 3,085-form list.
- Input handling: empty file → 10 FAILs exit 2; 1-word file → 12 FAILs; missing
  file → traceback (needs INSUFFICIENT/PARSE_ERROR states).
- Frequency-profile coverage flaw: OOV technical terms (HMAC, IPsec) are
  excluded from the rare-word ratio, so jargon-heavy lab reports get *falsely
  flagged* as "smooth mid-frequency AI prose" — a bias against our own genre.

3.6 **What is NOT the culprit:** syllable counting — 96.7% token-weighted
accurate vs a CMUdict extract (771 corpus types, 96.3% coverage), max error 2,
ASW bias ≤ 0.01, FRE shift ≤ 1.0 point. Don't touch it.

---

## 4. External research synthesis

### 4.1 Competitive landscape (strand A; research/06, ~46 sources)

Three market layers: academic language QA (Writefull, Paperpal, Trinka,
Grammarly, ProWritingAid, LanguageTool, Jenni, Scribbr, Curie — sentence-level
correction plus growing submission-compliance checklists, Paperpal's 30+
checks across six buckets); detector vendors (Turnitin, GPTZero, Originality,
Copyleaks, Pangram, Winston, Compilatio); humanizers (parasitic on layer 2,
sold almost entirely to students). Nobody sells process gating. Detector
evidence 2025-26 undermines the whole detection layer: honest AI *refine* edits
get flagged 64-80% of the time while post-humanizer text falls below 4% —
honest editing currently carries MORE sanction risk than evasion (Karr et al.
2026). Humanizers work on detectors but measurably degrade prose: best median
bypass 88.8% (HumanizerBench Oct 2026, not 100%); across 642 abstracts
humanization cut AWL ratio -0.036, TTR -0.094, raised mean sentence length
+4.8 words and word count +49 per ~180-word abstract (padding, register
flattening); DAMAGE fluency win-rate for the best humanizer tier is only 26% —
humanized text loses to the original 74% of the time. Adoptable ideas: see
§6 Stage 4-5 (protected-span lock, drift guard, submission-readiness pass,
claim-ledger validator, rule-pack architecture, bench harness, per-genre
profiles, provenance ledger, .docx I/O, local LanguageTool mechanics adapter).

### 4.2 Detection science (strand B; research/07, 30 cited works)

The field has moved from "can AI text be detected?" to fixed-FPR, robustness,
calibration, and mixed-authorship evaluation (RAID 6.28M texts; M4GT-Bench;
SemEval-2024 Task 8; PAN 2025-26). Headlines for us: naive thresholds can
produce FPR up to 100% for open-source detectors (RAID); a repetition penalty
alone cuts detector accuracy by up to 32 points; Binoculars — near-perfect on
Gemini — is only 41.86% accurate with 58% FNR on GPT-4 samples (model-relative
signal); Turnitin/Originality 2026 accuracy 0.61/0.69 with hybrid text worst
and scientific writing penalised (Hadra et al. 2026); professional editing
alone moves scores (Park et al. 2026 — Fast-DetectGPT FPR 24.9% on human
manuscripts); surface stylometry finds only small, genre- and model-specific
average differences; our phrase dictionary is "2023-era, GPT-3.5-centric folk
stylometry" — an uncalibrated additive score whose feature maxima sum to 126,
not 100, with double counting ('serves as' and 'not only…but' hit both the
dictionary and their dedicated features) and step-function cliffs
(+20 vs +10 for a difference inside the noise interval of a 10-sentence
sample). GLM and DeepSeek are absent from all benchmarks — any calibration
must use our own locally-generated corpus. v2 direction: stop answering "was
this written by AI?" with one number; answer (1) how AI-like is the surface
style relative to this genre/length/writer population, (2) which spans drive
it, (3) how confident we are — with 'insufficient evidence' as a first-class
output.

### 4.3 Writing-pipeline evidence (strand C; research/08, 30+ cited works)

What works and we should keep: planning/outline conditioning (DOC beat Re3 by
22.5 points on coherence via an *adherence controller*, not just an outline);
decomposition with running-state re-injection (LongWriter: 2k-word ceiling
broken into 20k+ via subtask decomposition); source-locking; the
verbatim-quote critique rule (CriticGPT's failure mode is hallucinated
objections — verbatim quotes are exactly the right control); human sign-off at
plan stage (external signal exactly where self-correction is weakest); section
budgets. What does not work: self-correction without external signal (Kamoi
et al. TACL 2024: "no major work shows successful self-correction… under fair
settings"; Huang et al. ICLR 2024); multi-agent debate (ChatEval 61.3→63.8%
accuracy — modest; 2025 ICLR evaluation: MAD "fails to consistently outperform
simpler single-agent strategies"); LLM judges as grade predictors (QWK ~0.6
essay scoring; near-random on hard pairs per JudgeBench; self-preference bias
scales with self-recognition — matters if the same family drafts and judges;
human rubrics can *reduce* model-human alignment, and alignment collapses
below rho ~0.3 on factuality-heavy content). Constraint mechanics: models
satisfy ~3 consecutive constraints on average (FollowBench) and neglect the
middle of long prompts (Lost in the Middle) — our context pin (thesis verbatim
+ function + seams + terminology + sources + citation rules + style rules) is
far past budget, with citation rules the most likely silent casualty.
Citations: 55% of GPT-3.5 and 18% of GPT-4 citations fabricated, 43%/24% of
real ones contain substantive errors, and models *defend incorrect citations
when asked to verify* — prompt-based auditing (our T06/P8) is the wrong
instrument; deterministic DOI resolution is the right one. Learning risk:
unrestricted generation improved practice performance +48% but left students
-17% worse than controls once access was removed (Bastani et al. 2024);
feedback-plus-revision works (g=0.55) but with extreme heterogeneity, and
strategy instruction (plan-draft-revise) is the single largest effect
(d=0.82). A pipeline that produces the essay for the student optimises the
artefact and corrodes the skill.

### 4.4 Metric norms (strand D; research/05, 30+ sources; test suite built)

Only 6 of 16 rows have a published mean AND SD (all readability, all
research-article prose: Yeung et al. 2018 — full text FKGL 13.83±1.70, FRE
32.11±8.56, ASL 20.31±2.74; abstracts harder: FKGL 16.92±3.02, ASL 23.56±5.83,
FRE 15.70±14.11). Four rows have a mean but no defensible band (AWL, hedges,
nominalization, MTLD). Five have no published anchor at all (CV, %>30-word
share, MTLD band, HD-D band, sentence-initial transition share). There are no
published norms for undergraduate lab reports as a genre. Consequence: five of
our current bands are inventions, and the ones with anchors are set on
plain-English targets applied to academic prose. Derivation rule going forward:
a band needs ≥3.3 SD width for a 10% two-sided deviation rate (≥3.9 SD for 5%)
— FRE and FKGL are too narrow even for the genre they came from.

---

## 5. Keep / fix / add

**Keep (evidence-aligned, differentiated):** the P0-P9 skeleton; source-locking
+ claim ledger; verbatim-quote critique rule; human sign-off at outline;
section budgets + seam sentences; changelog; pure-stdlib localness; the honest
style-not-authorship framing of detect; the 18-prompt library as raw material
(consolidated, not deleted).

**Fix (broken in v1.0):** all five measurement defects in §3.5; the band system
(genre-blind → genre×section percentile profiles; 16 rows → ≤8 scored
constructs; decision rule → k-of-constructs with a false-alarm budget); the
detector internals (coverage bug, double counting, step cliffs, GPT-3.5
dictionary → span-level, coverage-gated, genre-relative advisory).

**Add (gaps competitors expose + novel features):** mechanics via local
LanguageTool adapter; deterministic citation validation (DOI/Crossref/OpenAlex)
+ claim-ledger binding; similarity check vs locked sources; protected-span
lock; revision-drift guard (anti-humanizer regression check — the exact inverse
of every humanizer's measured signature); submission-readiness pass;
provenance/AI-use disclosure generator; .docx I/O; per-section QA;
voice-calibration completion; corpus + bench harness.

---

## 6. Update plan (staged; each stage has acceptance criteria and is test-gated)

### Stage 0 — Foundations (hours)
- `git init` + first commit; pin stdlib-only policy; add `tests/README.md`.
- Fast suite on every edit (`uvx pytest tests/ -q`); calibration marker runs
  only with `ACADWRITE_CORPUS` set and skips loudly otherwise.
- Golden freeze reviewed as a diff (env var `ACADWRITE_UPDATE_GOLDEN=1` to
  regenerate deliberately).
- **Accept:** suite green (229 pass / 42 xfail); repo initialised; no behaviour
  change yet.

### Stage 1 — Measurement correctness (metrics.py; ~1 day)
Fix exactly the defects the xfails document, in this order:
1. Splitter: drop bare `p.`/`pp.`; case-insensitive abbreviation matching with
   word boundaries; split after closing quotes; strip bullets, table rows,
   headings, equation fragments before counting.
2. Hedge lexicon: count bare epistemic verbs; acceptance target on the
   published sample 4.63 → 9.26 ± 0.2 per 1000.
3. Nominalization: one definition — strict suffixes
   (-tion/-sion/-ment/-ity/-ness/-ance/-ence/-ism) plus a short -al noun
   exception list; no -al adjectives.
4. MTLD: test the threshold before the end-of-text branch; oracle
   MTLD(200 identical tokens) == 10.0.
5. AWL family_match fix (or delete — qa.py uses the exact-form list).
6. Input states: INSUFFICIENT (<100 words or <5 sentences) and PARSE_ERROR;
   exit codes 3 (cannot evaluate) and 4 (bad input); 0/1/2 reserved for
   verdicts. No more 10-FAIL exit-2 on an empty file.
- **Accept:** all 42 xfails green or consciously re-marked; golden diff shows
  *only* the expected metric shifts; no tracebacks on missing/empty/short
  input; oracle tests pass.

### Stage 2 — Gate redesign (qa.py + data/bands.json; ~1 week)
1. **Construct collapse:** score ≤8 constructs — readability = FRE + AGL
   (mean of the five grade indices; the rest demoted to an informational
   small-multiples table); sentence structure = mean ASL + SD (CV and %>30
   demoted: deterministic functions); lexical diversity = informational only
   until length-conditioned; register scored only in register-formal mode;
   cohesion = transition share, section-conditioned; detector = separate
   verdict. Rule: no scored row may be a deterministic function of another.
2. **Per-genre×section band profiles:** cells keyed on deliverable type
   (essay / report / lab) and section (abstract / intro / methods / results /
   discussion / conclusion). `qa --genre lab --section methods FILE`. The
   scaffold already encodes the genre; the gate finally honours it.
3. **data/bands.json with provenance:** every band carries published|derived|
   empirical, cell, n, statistic, version; tests/test_bands.py freezes the
   table via AST comparison so a silent band edit cannot ship.
4. **Two-tier thresholds restored:** target band (WARN) + hard flag (FAIL),
   as documented in 03-metrics.md §6.
5. **Decision rule = k-of-constructs:** FAIL iff ≥2 construct families FAIL,
   or any row beyond q01/q99, or detector high/very-high; WARN iff exactly 1
   family FAILs or ≥2 rows WARN; PASS otherwise. Sized to a ≤5% document-level
   false-alarm rate on genuine in-genre text.
6. **Voice mode as data, not exemptions:** for the lab_report cell, register
   rows report "profile vs target genre" and never enter the verdict. (The
   current hand-written exemption list is internally inconsistent — it exempts
   FKGL while requiring FRE, Fog, SMOG, which are the same latent quantity.)
- **Accept (on the current corpus, then verified on the Stage-7 corpus):**
  published-academic sample 10 FAIL → 0-1 FAIL/~4 WARN; test_converged 2 → 0;
  test_human → 0-1; AI fixture keeps its genuine FAILs; `test_gate_can_pass`
  XPASSes; `test_no_band_is_permanently_amber` passes (HD-D is 7/7 WARN today).

### Stage 3 — Detector v2 (detect.py; ~1 week)
1. Reframe the output: "stylistic AI-likeness", caveat inline (next to the
   number, not in a footer): revision signal, not authorship evidence; cannot
   distinguish generation from polishing, editing, or L2 academic style.
2. Fix the coverage/OOV gate: coverage = content tokens in the rank list /
   all content tokens; <0.85 → suppress the frequency feature, report
   "insufficient lexical coverage"; else assign OOV tokens to a >10,000-rank
   bin and use the full rank-percentile distribution.
3. Feature dependency map: each span counted once under its most specific
   category (kills the 'serves as' and 'not only…but' double counting).
4. Replace step functions with continuous z-scores against a genre/length-
   matched baseline: z = (x − median_genre) / (1.4826·MAD_genre). Logistic
   calibration comes later with the corpus (Stage 7); until then z-scores are
   reported without a probability claim.
5. Span-level output: which paragraphs/sentences drive each signal; document
   verdict may be "mixed / insufficient evidence".
6. Phrase dictionary → 50-80 families with empirically-estimated log-odds
   once the corpus exists; until then keep it as a revision prompt with
   spans, not a scored feature at 40% weight.
- **Accept:** direction preserved on fixtures (AI high / human low /
   converged low); no span double-counted (property test); coverage-gated
   freq feature off for jargon-heavy lab fixture (was falsely flagged);
   short samples (<~300 words) get explicit uncertainty bands.

### Stage 4 — Protection & drift guard (the novel features; ~1 week)
1. **Protected-span lock:** extract framework names, CVE/RFC identifiers,
   algorithm names, inline math, citation strings, code blocks from the
   terminology ledger + regexes; every revision/humanization pass ends with a
   diff asserting every protected span survived byte-identical. (Workflow
   rules already demand this; make it code.)
2. **Revision-drift guard:** snapshot AWL coverage, MTLD, HD-D, mean sentence
   length, TTR, word count before each pass; fail the pass if the text padded
   (word count up > tolerance) or flattened (diversity down, MSL up — the
   exact measured humanizer signature). This is the anti-humanizer: it rejects
   the degradation that commercial humanizers sell.
3. Number/token invariance check across all passes (every digit, unit, table
   row, citation byte-identical — already validated manually on report v5;
   automate it).
- **Accept:** mutation tests — seed a revision that changes a number, drops a
  citation, pads word count +10%, flattens diversity; guard catches all four;
  golden clean revision passes with zero false positives on the corpus.

### Stage 5 — Citation, similarity, submission, mechanics, I/O (~1-2 weeks)
1. **Claim-ledger citation validator:** every empirical claim carries a source
   ID; report uncited claims, orphan references, duplicate citations, claims
   whose source is not in the reference list.
2. **Deterministic reference resolution:** store DOI + retrieval date + quoted
   span per source block; resolve every DOI against Crossref/OpenAlex at P8;
   block final QA on unresolved references or unmatched title/author/year.
   Never ask the model whether its references are real.
3. **Similarity check:** local n-gram overlap against the locked source grid
   (catches accidental close paraphrase — the real plagiarism risk).
4. **Submission-readiness pass** (Paperpal's six buckets, wired to our data):
   language, references, structure & word counts per section, figures/tables
   & callouts, disclosures (AI-use statement), metadata (title/keywords).
5. **Provenance + AI-use disclosure generator:** per-section first-draft and
   revision timestamps, revision counts, source-to-claim map, honest AI-use
   statement (process evidence — the ethical alternative to evasion).
6. **Mechanics via local LanguageTool adapter:** clearly separated
   `--mechanics` mode; merges findings as a distinct section (grammar is the
   #1 gap for an L2 writer; we cannot build a grammar engine, so adopt).
7. **.docx ingest/export** via stdlib `zipfile` + `xml.etree`.
- **Accept:** validator catches seeded fabrications/orphans/duplicates/claim-
  source mismatches; Crossref resolution verified on 20 real DOIs + 5 fake
  ones; disclosure generator produces a coherent statement from a real
  project dir; .docx round-trip preserves text and headings.

### Stage 6 — Workflow upgrades (skill.md + references; ~1 week)
1. **Context-pin hard budget (R2):** thesis (1 sentence), section function
   (1 line), previous seam (1), next seam (1), ≤5 defined terms, source IDs
   (not full citations). Non-negotiables first AND repeated last (Lost in the
   Middle). Style rules and full sources → a reference block the model may
   consult. Add a post-draft compliance check listing each constraint and
   whether it was met — silent drops surface.
2. **Global coherence controller between drafting and critique (R8):** one
   pass over the assembled draft checking thesis drift, repeated claims,
   undefined/redefined terms, seam mismatches, argument order vs outline.
   This is the DOC-controller analogue and the largest structural gap in v1.
3. **Critique redesign (R5):** pairwise anchoring — supply the rubric's top
   three criteria + two anonymised exemplars (one distinction, one 2:1) and
   ask which the draft is closer to, decided by quoted lines; three ranked
   candidate reasons each with quoted evidence and a proposed fix; anchor on
   warrants (claim/evidence/warrant per paragraph), not adjectives. Keep the
   verbatim-quote rule; auto-discard non-quoting objections.
4. **Revise passes 3 → 2 (R6):** keep concision; merge register+voice into
   one pass driven by the author's own exemplars rather than abstract rules;
   require a diff per pass; reject edits that change claims; stop rule — a
   pass producing no rubric-relevant change ends the loop.
5. **P7 reframe: voice fidelity, not evasion (R9).** Remove the
   detector-evasion framing entirely. The humanization goal is achieved by
   the voice pass + drift guard (Stage 4) — moving the draft toward his own
   measured style, not away from a detector. Detector scores are unreliable
   and biased against L2 writers (61.3% false-positive rate); paraphrasing to
   defeat them is misconduct risk, not a quality feature. Keep the humanizer
   *skill* as a style-revision library (its 34 patterns are good writing
   advice); delete the framing that ties it to detectors.
6. **Templates 18 → 6-7 archetypes (R10):** intro/theory, method, results,
   discussion, critique, conclusion, abstract — one pin schema and one rubric
   shared across them. Pending ablation evidence (Stage 7 measurement
   harness); do not delete the library, consolidate it.
7. **Deterministic work out of prompts (R12):** citation formatting (IEEE
   numbering by first citation, APA 7 et-al rules, Harvard variants), word
   counts, reference lists, heading checks → code, not prompt instructions.
   Frees constraint budget for what only a model can do.
8. **Finish the voice calibration** (user action): batch-01's 7 passages,
   5-10 minutes each, then re-derive the rules from 8 pairs instead of 1 and
   re-label the profile "measured from n=8 pairs" honestly.
- **Accept:** new skill.md ≤60% of current length; compliance check catches a
  seeded constraint violation; coherence controller catches seeded thesis
  drift and a repeated claim; critique output quotes verbatim 100% of the
  time on 5 seeded drafts.

### Stage 7 — Corpus, calibration, and the measurement harness (ongoing; the big lift)
1. **Reference corpus:** genre×section cells (lab_report, essay_argumentative,
   abstract, intro, methods, results, discussion); ≥30 documents per cell
   (60 preferred), human-written only, one tokenizer version. Manifest per
   document: sha256, genre, section, words, ASW, all metric values, date,
   code hash. Literature numbers may seed cells as a prior only — our
   tokenizer differs (published implied ASW 1.82 vs our measured 1.92 on
   comparable prose moves FRE by 8 points).
   - Practical sources: the author's own marked assignments (he has the marks),
     PolyU course papers, top-cited RA sections under fair use for
     calibration, classmates' consenting drafts.
2. **AI fixtures:** GLM-5.3 and DeepSeek texts generated locally (we have the
   models and they are absent from every benchmark) — matched prompts, topics,
   lengths; hybrids at 10/25/50/100% polish levels. AI text never bands the
   human corpus; it is used only for discrimination tests.
3. **Estimation:** robust median/MAD per cell (or 2% trimmed mean/SD); length-
   conditioned quantile regression for MTLD/HD-D/FRE at short lengths; 1,000
   bootstrap resamples per cell for percentile CIs.
4. **Band derivation:** PASS = q05-q95 of the cell; WARN = q01-q05 ∪ q95-q99;
   FAIL = outside q01/q99. Enforce width ≥3.3 SD_cell (else widen or demote),
   width ≥2× test-retest spread under tokenizer perturbation + 200 typo/format
   edits (ICC ≥0.7 or demote to informational), and n≥30 or [uncalibrated]
   (cannot FAIL).
5. **Validation on held-out authors** (never random rows — author-level splits
   or accuracy inflates): false alarm ≤5% hard-fail / ≤15% warn on genuine
   in-genre text; per-band FAIL ≤10%; AUROC ≥0.75 vs machine-degraded fixture
   set for the detector; verdict agreement ≥90% under tokenizer perturbation;
   100% of FAILs map to a named edit (actionability).
6. **Measurement harness for the workflow itself (R1 — the anti-proliferation
   rule):** 40-60 past assignments across disciplines with human marks;
   four conditions (P0-P3 only; + one critique-revise pass; + gates; full
   pipeline); report Spearman/QWK vs human marks, per-stage cost/latency and
   marginal gain. Keep only stages that pay for themselves. This is what makes
   the workflow falsifiable — currently nothing is.
7. **Freeze and govern:** data/bands.json carries the corpus manifest hash;
   recalibration pastes before/after false-alarm rates on the frozen corpus;
   cells expire after 12 months or 100 new documents.

---

## 7. Test plan (how to test the system after the update)

The suite exists (`tests/`, 229 pass / 42 xfail / 7 skip). Nine layers are
already implemented; layers 10-11 are added by the update. Run:
`uvx pytest tests/ -q` (fast, every edit) and
`ACADWRITE_CORPUS=... uvx pytest -m calibration` (corpus-dependent, on
recalibration).

| # | Layer | What it proves | State |
|---|---|---|---|
| 1 | Unit/closed-form | Every readability formula re-derived to 1e-9 from intermediates; syllable accuracy budget vs CMUdict (771 types): ≥95% token-weighted, max error ≤2 | green |
| 2 | Properties | Duplication invariance (the 6-indices-2-DOF proof); lengthening sensitivity exact to 1e-9; determinism; purity; 5k-token performance budget for O(n²) MTLD | green |
| 3 | Oracles | HD-D vs exact `math.comb` hypergeometric (1e-9); MTLD vs literal McCarthy transcription; analytic case MTLD(200)==10.0 | xfail → green in Stage 1 |
| 4 | Segmentation table | 22 lab-report constructs (decimals, percentages, e.g./i.e./et al., Fig./vs., p<.05, n=30, DOIs, URLs, lists, bullets, tables, equations, quotes, headings, word-final-p) | 12 xfail → green in Stage 1 |
| 5 | Lexicon contracts | Hedge semantics ("may be" = 1 not 2; bare indicate/suggest/appear count); nominalization excludes -al adjectives; AWL hygiene (3,085 forms, no function words); documented passive/transitions false positives | green → tightened in Stage 1 |
| 6 | Band/decision contracts | Band table frozen via AST vs data/bands.json literal (silent band edits cannot ship); boundary semantics; verdict/exit consistency; published full-text vector passes; published abstract vector passes (genre finding); `test_gate_can_pass`; `test_no_band_is_permanently_amber` | green; abstract xfail flips in Stage 2 |
| 7 | CLI contracts | Real subprocess: exit codes match library for all samples; --json key set frozen; no NaN/Infinity in JSON; determinism; missing/empty/short files → clean states, never tracebacks | xfail → green in Stage 1 |
| 8 | Golden regression | Every metric frozen at 6dp + every row status + exit code per sample; deliberate regeneration only via env var + bands.json manifest bump; tokenizer/lexicon changes become reviewed diffs | green; re-freeze per stage |
| 9 | Statistical calibration (marker `calibration`) | Manifest declares every genre with n≥30; false-alarm ≤5% hard-fail, ≤15% warn; per-band FAIL ≤10%; every band's PASS rate ≥50%; per-genre band resolution | added in Stage 7 |
| 10 | Protection & drift (new in Stage 4) | Seeded corruption (changed digit, dropped citation, +10% padding, diversity flattening) is caught by the drift guard / protected-span lock; zero false positives on golden clean revisions | new |
| 11 | End-to-end workflow (new in Stage 5) | Fresh `acadwrite new` project → gates run per section and whole doc; claim-ledger validator catches seeded fabrications; Crossref resolver handles 20 real + 5 fake DOIs; disclosure generator output sane; .docx round-trip preserves text/headings | new |

**Post-update acceptance targets (the definition of done):**
1. All 42 current xfails green (Stage 1) or consciously re-marked.
2. The gate can pass: published-academic 10 FAIL → 0-1 FAIL / ~4 WARN;
   test_converged → PASS or 0 FAIL; test_human → ≤1 FAIL; the AI fixture
   still FAILs (detector direction preserved: AI 68 / human 14 / converged 8
   band separation intact, or improved, after detector v2).
3. Document-level false-alarm rate ≤5% hard-fail on genuine in-genre text
   (Stage 7 validation; interim check on the current corpus in Stage 2).
4. No span double-counted; jargon-heavy lab fixture no longer falsely flagged
   by the frequency feature (Stage 3 property + fixture tests).
5. Drift guard: 4/4 seeded corruptions caught, 0 false positives (Stage 4).
6. Workflow: compliance check catches seeded constraint violation; coherence
   controller catches seeded thesis drift + repeated claim; critique quotes
   verbatim 100% on seeded drafts (Stage 6).
7. Golden files re-frozen and the full diff reviewed before each stage merges.

---

## 8. Open decisions for the author

1. **P7 humanize framing** — research says humanizers measurably degrade prose
   (padding, register flattening, diversity loss) and detector evasion is both
   unreliable and misconduct risk; voice fidelity + drift guard achieves the
   real goal better. Recommend reframe (Stage 6.5); your call.
2. **Voice calibration** — batch-01's 7 passages need ~35-60 minutes of your
   writing. Highest-value personal action in the whole plan; everything in the
   voice system is currently n=1.
3. **Corpus scale** — Stage 7 full design needs ≥30 human docs per genre×section
   cell. Minimum viable: your own marked assignments + PolyU course papers for
   two cells (lab_report full text, essay_argumentative full text) to start.
4. **Template consolidation** — 18 → 6-7 archetypes is recommended but gated on
   the measurement harness (Stage 7.6); do you want the consolidation now
   (cleaner) or after ablation (evidence-first)?
5. **Mechanics adapter** — local LanguageTool via Docker/Java is the only
   non-Python dependency introduced (still local + free + LGPL). Acceptable?

---

## 9. Source index

- research/05-norms-and-recalibration.md (strand D — norms, band audit,
  recalibration protocol, test suite design; 25KB)
- research/06-competitive-landscape.md (strand A; 34KB, ~46 sources)
- research/07-detection-science.md (strand B; 49KB, 30 cited works)
- research/08-pipeline-evidence.md (strand C; 33KB, 30+ cited works)
- tests/ (the executable version of this document; 278 tests)
- Key external anchors: Yeung et al. 2018 (readability norms);
  Hyland 1998 (hedging by discipline); Al-Adeimi 2017 (nominalization);
  Coxhead 2000 (AWL); Dugan et al. 2024 RAID; Hans et al. 2024 Binoculars;
  Liang et al. 2023 (61.3% ESL false positives); Sadasivan et al. 2024;
  Karr et al. 2026 (humanizer evidence); Masrour et al. 2025 DAMAGE;
  HumanizerBench Oct 2026; Hadra et al. 2026 (Turnitin/Originality accuracy);
  Park et al. 2026 (editing confound); Walters & Wilder 2023 (citation
  fabrication); Kamoi et al. 2024 (self-correction negative); Madaan et al.
  2023 Self-Refine; Yang et al. 2023 DOC; Zhao et al. 2024 LongWriter;
  Zheng et al. 2023 (LLM-as-judge); Kucia et al. 2026 (concise prompts);
  Bastani et al. 2024 (learning harm); Fleckenstein et al. 2023 (AWE g=0.55);
  Graham & Perin 2007 (d=0.82); FollowBench; Lost in the Middle.
