# AI-text detection and humanization — research brief

Compiled for the academic writing assistant project (undergraduate, STEM + general, English).
Last updated: 2026-10-28. All claims carry an inline source; vendor claims are labelled as such.

**Bottom line for the product.** Detectors are statistical classifiers with high error rates on exactly the
population we serve (EFL/ESL undergraduates, technical prose, short texts). In the largest independent
benchmark no tool exceeded 80% accuracy even before evasion, accuracy on machine-paraphrased text fell to
26%, and the best-documented fairness failure is a 61.3% false-positive rate on human-written TOEFL essays. So the assistant must never say
"this is AI" or "this will pass Turnitin". Its defensible job is: flag *stylistic* tells (lexical overuse,
flat rhythm, formulaic transitions), explain why each is weak writing, and suggest a concrete rewrite.
That is a writing-quality feature, not a detector-evasion feature.

---

## 1. How detectors actually work

### 1.1 Perplexity and burstiness (GPTZero's original model)

- **Perplexity** is the model's average surprisal at each token: `PPL = exp(-(1/N) Σ log p(w_i | w_<i))`.
  Low perplexity = the text is highly predictable = statistically AI-like. GPTZero's own guidance:
  "there isn't an absolute scale for perplexity, but generally, a perplexity above 85 is more likely than
  not from a human source" ([GPTZero, perplexity & burstiness](https://gptzero.me/news/perplexity-and-burstiness-what-is-it)).
- **Burstiness** is the *variance* of that signal across the document — GPTZero describes it as "a measure
  of how much the perplexity varies over the entire document", and notes models "write with a very
  consistent level of AI-likeness" while people "vary their sentence construction and diction"
  ([GPTZero support](https://support.gptzero.me/articles/9585228410-how-do-i-interpret-burstiness-or-perplexity)).
  In the original implementation burstiness was computed as the standard deviation of *per-sentence*
  perplexity, i.e. a rhythm measure rather than a raw sentence-length measure
  ([Skyline Academic summary](https://skylineacademic.com/blog/perplexity-burstiness-ai-detection)).
- **Important correction to the folklore:** GPTZero states that "as of autumn 2023, GPTZero no longer uses
  perplexity and burstiness for its AI detection because we migrated to a deep-learning based architecture"
  ([GPTZero](https://gptzero.me/news/perplexity-and-burstiness-what-is-it)). The two metrics survive as
  explainability features ("seven indicators"), not as the decision rule. Any tool that claims to
  "replicate GPTZero" via PPL+burstiness is modelling the 2023 version.
- Consequence for us: perplexity is *language-model-specific*. A text scored against GPT-2, a 2026
  frontier model, and an academic-domain model gives three different numbers. Treat PPL as a heuristic,
  never a verdict.

### 1.2 GLTR — n-gram frequency ranking, made visible

GLTR (Gehrmann, Strobelt & Rush, ACL 2019) scores every token by its **rank** in the detector model's
next-word distribution and colour-codes it:

| Bucket | Colour | Meaning |
|---|---|---|
| top 10 | green | model's first-choice words |
| top 100 | yellow | plausible |
| top 1,000 | red | unusual |
| > 1,000 | purple | model would not have chosen it |

Human text has far more red/purple. Measured results from the paper
([PDF](https://par.nsf.gov/servlets/purl/10393945)):

- Ranking features separate human from generated text with **AUC 0.87 ± 0.07** (top-k buckets, GPT-2),
  vs **0.63 ± 0.11** for a bag-of-words baseline.
- The **odds ratio for a word outside the top 100 predictions is 5.32**; for being the top-1 prediction it
  is 0.09. Real text uses words outside the top 100 **2.41× as often** as generated text (1.67× for BERT).
- Human ability: **54.2% accuracy without the overlay, 72.3% with it** (+18.1 points, p < 0.001, n=35).
  That 54% baseline is the single most useful calibration number in the literature: untrained readers are
  at chance.
- Backend is GPT-2 117M + BERT; tokens are ranked against a 2019 model, so GLTR's colours are now a
  historical baseline, not a frontier detector.

### 1.3 Supervised classifiers — Turnitin, Originality.ai, current GPTZero, Copyleaks

These are fine-tuned transformer classifiers trained on labelled human/AI pairs, scoring sentences and
then aggregating. What is publicly known:

- **Turnitin**: sentence-level model; a document is reported as AI only when **more than 20% of sentences
  exceed its threshold**; scores in the **1–19% range are not shown at all** ("no score or highlights are
  attributed") to limit false positives; qualifying text capped at **30,000 words**; in **August 2025** it
  added explicit detection of **"AI bypasser" (humanizer) output**
  ([Turnitin release notes](https://guides.turnitin.com/hc/en-us/articles/28294949544717-AI-writing-detection-model)).
  Launch claim (April 2023) was 98% confidence with <1% document false positives; the current whitepaper
  figure is **0.51% document-level FPR on academic writing, ≈1 in 200**
  ([Pangram summary of Turnitin whitepaper](https://www.pangram.com/blog/all-about-false-positives-in-ai-detectors)).
- **Originality.ai**: "supervised learning of a carefully fine-tuned large AI language model" fed
  "millions of carefully selected records of known AI and known human content"
  ([Originality.ai](https://originality.ai/blog/ai-accuracy)); vendor claim 99%+ accuracy at <3% FPR;
  their own threshold study reports 99.4% at the default 15% "AI allowed" setting but 88.7% at 40%
  ([Programs.com tracker](https://programs.com/resources/ai-detector-accuracy)).
- **GPTZero (current)**: deep-learning classifier with sentence- and paragraph-level output plus
  `document_classification` ∈ {HUMAN_ONLY, MIXED, AI_ONLY} and a `confidence_category`
  ([GPTZero developers](https://gptzero.me/developers)). Vendor claims: **96.5% accuracy on mixed
  documents**, FPR **<1%**, and a de-biased **1.1% FPR on TOEFL essays** — a direct response to Liang et al.
- **Copyleaks**: returns `classification`, `probability` and character/word spans per match, with a
  `sensitivity` parameter (1–3) in the request body
  ([Copyleaks API](https://docs.copyleaks.com/reference/actions/writer-detector/check)).
- Structural weakness of all of them: they learn a decision boundary on a training distribution. New model
  families, translated text, heavy editing, and non-native prose all shift the input off that boundary.

### 1.4 Watermarking

Kirchenbauer et al., ICML 2023 ([paper](https://arxiv.org/abs/2301.10226)): before each token, hash the
previous token into a pseudo-random partition of the vocabulary; softly **promote the "green" set** during
sampling. Detection counts green tokens and runs a z-test.

- Default parameters in the paper's worked example: **γ = 0.25** (25% green list), **δ = 2.0** logit bias.
- Detectable from **as few as 25 tokens**; false positives are "statistically improbable" and expressed as
  a p-value (their Figure 1 example gives **p ≈ 6 × 10⁻¹⁴** for 28 green tokens where 9 were expected).
- Key is tiny: **≈140 bits** suffices.
- Requires the *generator* to cooperate. Open-weight local models, or any API without watermarking, are
  invisible to it. Google's SynthID is the production example.

### 1.5 Zero-shot statistical detectors — DetectGPT, Binoculars

- **DetectGPT** (Mitchell et al., 2023): AI text sits at a **local maximum of the model's log-likelihood**.
  Perturb the passage with T5 mask-filling; if the original has higher likelihood than its perturbations,
  it is machine text ("probability curvature"). Reported **AUROC 0.95** on GPT-NeoX-20B fake news, beating
  zero-shot baselines in 14 of 15 dataset/model combinations
  ([alphaXiv summary](https://www.alphaxiv.org/abs/2301.11305)). Needs white-box log-probabilities.
- **Binoculars** (Hans et al., ICML 2024): ratio of **perplexity** (observer model) to **cross-perplexity**
  (performer model) between two closely related LLMs; no training data required. Reported **>90% of
  ChatGPT-generated samples detected at a 0.01% false-positive rate** without training on ChatGPT data
  ([ACM DL abstract](https://dl.acm.org/doi/10.5555/3692070.3692768),
  [code](https://github.com/ahans30/Binoculars)). This is the strongest published zero-shot result, but it
  needs both models locally and its advantage collapses under paraphrase (see §2).

### 1.6 Why the whole class is fragile

Sadasivan et al. prove an **impossibility bound**: the AUROC of any detector is bounded by the total
variation distance between human and machine text distributions, so as models imitate humans better, even
the optimal detector approaches random guessing
([arXiv:2303.11156](https://arxiv.org/abs/2303.11156)). Empirically they also show a **spoofing attack**:
an adversary who probes a watermarked API can infer the signature and inject it into human text,
dropping detector AUROC from 99.8% to 1.3% — i.e. detectors can be turned into false-accusation machines.

---

## 2. Reliability: what the benchmarks actually measured

| Study | Design | Headline numbers |
|---|---|---|
| **Liang et al. 2023**, *Patterns* ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10382961/)) | 7 commercial detectors; 91 TOEFL essays (non-native) + 88 US 8th-grade essays | **61.3% average false-positive rate** on TOEFL essays vs near-perfect on native 8th-grade essays. All 7 flagged **19.8%** of TOEFL essays unanimously; **at least one** flagged **97.8%**. Vocabulary enhancement ("sound more like a native speaker") cut FPR from **61.3% → 11.6%** (−49.7%). A self-edit prompt ("elevate the provided text by employing literary language") drove detection of *AI-written* admissions essays and abstracts to **near zero**. |
| **Weber-Wulff et al. 2023**, *IJEI* ([Springer](https://link.springer.com/article/10.1007/s40979-023-00146-z)) | 14 tools (12 public + Turnitin + PlagiarismCheck), 54 documents in 6 conditions | **Every tool below 80% accuracy** under strict binary scoring; only Turnitin, Compilatio, GPT-2 Output Detector, Crossplag, Go Winston cleared 70%. Human-written: **96%** accuracy. Machine-translated human text: **−20 points**. Machine-generated then **lightly human-edited: 42%** accuracy (≈ chance-ish). Machine-generated then **machine-paraphrased: 26%**. For **GPTZero, half of all positive classifications were false accusations**. 13 of 14 tools produced false negatives on unedited AI text; only Turnitin caught all of it. |
| **Sadasivan et al. 2023/24**, TMLR ([arXiv](https://arxiv.org/abs/2303.11156)) | Recursive paraphrasing against watermark, neural, zero-shot, retrieval detectors; ~300-token passages | Watermarked OPT-13B: **99.8% → 9.7% TPR @1% FPR after 5 paraphrase rounds** (below 50% after two). DetectGPT: **96.5% → 25.2% AUROC**. OpenAI RoBERTa detector: **100% → 60% TPR**. Retrieval-based (Krishna) detector: **100% → <60%**. Text quality held: 70–83% of paraphrases rated high quality for content, 88–89% for grammar. |
| **Perkins et al. 2024**, *IJETHE* ([Springer](https://link.springer.com/article/10.1186/s41239-024-00487-w)) | 6 detectors, n = 805 samples, simple evasion edits | Detector accuracy fell by **17.4 percentage points** under simple manipulations; baseline mean accuracy in their sample was only **39.5%**, i.e. **17.4%** after edits (figures as summarised in [Masrour et al. 2025](https://arxiv.org/pdf/2501.03437)). Conclusion: not usable to determine misconduct. |
| **Cheng et al. 2025**, *Advances in Simulation* ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12752165)) | 3 free detectors (ZeroGPT, PhraslyAI, Grammarly) × 5 authorship conditions; 5 blinded human raters | Tools separated conditions (p<0.001) but **inter-tool ICC 0.57–0.95** — poor agreement on absolute scores. **Human accuracy 19%**, indistinguishable from chance. |
| **Pangram 4 technical report 2026** ([arXiv](https://arxiv.org/html/2607.27183v1)) | 1,000,000 human English documents (FineWeb) | **41 false positives = 0.0041%** FPR, 95% CI (0.0032%, 0.0050%). Best published FPR; a vendor self-report. |
| **EFL detector study 2026**, *IJEI* ([Springer](https://link.springer.com/article/10.1007/s40979-026-00213-1)) | 192 texts: authentic pre-ChatGPT EFL writing, professional human text, AI text, hybrid | **Originality 0.69 accuracy vs Turnitin 0.61**; macro recall 0.60 vs 0.51. Both **poor on hybrid text**; accuracy **fell as text length and genre variation increased**; both did worse on **scientific writing** than humanities; Originality trended better on professional than EFL writing (fairness concern). |

### Reading the numbers

1. **The false-positive risk is not symmetric.** Errors concentrate on non-native, simple, and formulaic
   prose — the opposite of the intuition that "bad writing looks human". Liang's mechanism is explicit:
   detectors key on low perplexity, and limited lexical range produces low perplexity. Advising an EFL
   student to "write more simply" therefore *increases* their risk. This is the single most important
   design constraint for our tool.
2. **Paraphrase beats detection, reliably.** Every independent benchmark that applied machine paraphrase
   saw accuracy collapse to 26–30%. Watermarks included (SynthID: **87.6% → 5.4% TPR @5% FPR** after one
   DIPPER pass, [Masrour et al.](https://arxiv.org/pdf/2501.03437)).
3. **Short texts are unreliable.** Turnitin refuses to score under 300 words and suppresses 1–19%;
   Originality says accuracy degrades below 100 words. A 150-word paragraph check is noise.
4. **Vendor numbers are not comparable.** 98%, 99%, 99.98% and 0.0041% FPR are measured on different
   corpora with different thresholds. The only fair comparison is a shared benchmark (RAID, or a local
   eval on our own student-writing sample).

---

## 3. Linguistic features: what detectors and humans key on

### 3.1 Lexical overrepresentation — measured, not guessed

Two studies give hard frequencies.

**Kobak et al. 2024** ([arXiv:2406.07016](https://arxiv.org/html/2406.07016v1)) analysed **14.2M PubMed
abstracts (2010–2024)** and computed "excess" word usage versus a 2021–22 linear projection:

- `delves` **r = 25.2×** (25 times more frequent than expected), `showcasing` **9.2×**, `underscores` **9.1×**.
- Frequent words: `potential` **δ = +4.1 percentage points** of abstracts, `findings` **+2.7**, `crucial` **+2.6**.
- **329 excess words** in Q1 2024 vs 188 at the Covid peak; of **280 excess style words in 2024, 66% were
  verbs and 18% adjectives** (previously excess vocabulary was mostly nouns).
- Combining 209 rare style words gives a lower bound of **Δ = 10.3%** of 2024 abstracts LLM-processed; a
  non-overlapping set of ten common words (`across, additionally, comprehensive, crucial, enhancing,
  exhibited, insights, notably, particularly, within`) gives **9.8%** — independent confirmation. Published
  version: **≥13.5%**. By sub-corpus: computational fields ≈20%, China/Korea/Taiwan >15%, UK/NZ ≤3%,
  *Sensors* (MDPI) 24%, *Cureus* 20%, Nature/Science/Cell ≈6%.

**Juzek & Ward 2025** ([arXiv:2412.11385](https://arxiv.org/html/2412.11385v1)) built a three-step filter
(2020→2024 spike, no extra-linguistic explanation, over-used by ChatGPT-3.5) over 26.7M abstracts and
produced **21 focal words**. Occurrences per million (opm), 2020 → 2024:

| Word | 2020 | 2024 | Increase |
|---|---|---|---|
| delves | 0.21 | 14.38 | **+6,697%** |
| delved | 0.12 | 2.90 | +2,240% |
| delving | 0.12 | 2.38 | +1,817% |
| showcasing | 0.59 | 8.79 | +1,396% |
| delve | 0.58 | 8.50 | +1,375% |
| boasts | 0.11 | 1.15 | +918% |
| underscores | 4.50 | 45.19 | +904% |
| intricacies | 0.60 | 5.22 | +773% |
| surpassing | 1.37 | 10.50 | +667% |
| intricate | 6.22 | 44.22 | +611% |
| underscoring | 2.70 | 17.17 | +537% |
| garnered | 2.44 | 13.13 | +437% |
| emphasizing | 8.30 | 41.27 | +397% |
| realm | 2.25 | 10.85 | +381% |
| groundbreaking | 0.87 | 3.75 | +330% |
| advancements | 12.49 | 47.17 | +278% |
| aligns | 1.55 | 5.68 | +267% |

Scale check from their appendix: ChatGPT-3.5 writes `delves` at **183.17 opm**, PubMed human abstracts at
**0.32 opm** — a **~570×** overrepresentation. `intricate` 163.04 vs 6.22; `realm` 10.74 vs 2.27.

**Vocabulary drifts by model generation** — useful because our users are writing in 2026, not 2023
([Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), which
aggregates the peer-reviewed lists):

- *2023–mid-2024 (GPT-4)*: additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner,
  intricate/intricacies, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament,
  valuable, vibrant.
- *Mid-2024–mid-2025 (GPT-4o)*: align with, bolstered, crucial, emphasizing, enhance, enduring, fostering,
  highlighting, pivotal, showcasing, underscore, vibrant.
- *Mid-2025–mid-2026 (GPT-5)*: emphasizing, enhance, highlighting, showcasing.
- *Mid-2026 onward (GPT-6)*: challenge, clearer, dependable, echoed, foster, leverage, matters,
  multifaceted, practical, prioritize, quietly, steady, universally — with shorter sentences pinned to a
  **strict 8–20 word range**.

Practical implication: a 2023-era banned-word list (`delve`, `tapestry`) is now a *weak* signal, while
`emphasizing / highlighting / showcasing / enhance` are the durable ones. Our dictionary must be
versioned, not static.

### 3.2 Syntactic and rhythmic tells

- **Low burstiness.** Human academic prose alternates long analytic sentences with short claims; LLM output
  clusters at a uniform medium length. One vendor's measurement on 200 samples: sentence-length SD
  **8.2 words (human) vs 4.1 (GPT-4o) vs 5.3 (Claude)**
  ([ProofreaderPro](https://proofreaderpro.ai/blog/what-is-burstiness-ai-writing)) — vendor data, treat as
  indicative. GPTZero's own framing is the variance of per-sentence perplexity, not raw length.
- **Uniform paragraph length.** One claim + one elaboration + one significance clause per paragraph,
  repeated to the same depth. Human paragraphs in real essays are lumpy: a two-sentence paragraph after a
  200-word one.
- **Repetitive sentence openers.** "The/This + noun + verb" chains; every paragraph starting with a
  transition; every list starting with the same grammatical frame.
- **Participle tails.** A comma + `-ing` clause appended to assert significance: "…, highlighting the
  importance of X", "…, underscoring its role as Y", "…, reflecting broader trends". This is the single
  most-cited syntactic tell in the Wikipedia field guide
  ([§Superficial analyses](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing#Superficial_analyses)).
- **Copula avoidance.** "serves as", "stands as", "represents", "constitutes", "functions as" instead of
  "is/are" ([§Avoidance of basic copulatives](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)).
- **Negative parallelism / rule of three.** "not only X but also Y", "not X, but Y", "X, Y, and Z" triads
  in nearly every paragraph.
- **Excessive transitions.** Furthermore/Moreover/Additionally at sentence starts, one per paragraph,
  performing logical work the sentences do not actually do.
- **Hedge uniformity.** Every claim hedged at the same strength ("may", "can", "often", "tends to"), so
  nothing is staked out. Human writers hedge selectively and commit elsewhere.
- **Formatting residue.** Em-dash overuse (2022–Sep 2026), curly quotes, markdown bold lead-ins, title-case
  headings, "**Key points:**" blocks ([Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)).

### 3.3 What humans actually notice (and how badly they do)

- **Humans are near chance.** 19% accuracy in Cheng et al. 2025 (5 raters, 5 conditions); **54.2%** in the
  GLTR study without tooling. A 2025 German-thesis study found **57% recognition of AI texts and 64% of
  human texts** ([Wikipedia summary](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), citing
  Fiedler 2025).
- **Experts with a rubric do better.** A 2025 preprint reports a subset of expert annotators identifying
  **90% of AI text with a 3.3% false-positive rate** on human text; casual participants were barely above
  chance ([Wikipedia summary](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), citing Russell 2025).
- **What they cite when asked** is content-level, not statistical: generic examples, no specific numbers
  or names, no citations to page-level detail, everything "important" and nothing at stake, and a
  conclusion that restates the introduction without answering the question. That is also the most
  defensible thing for our tool to flag — it is a *writing* critique, not an authorship accusation.

---

## 4. Humanization: what professionals do, what the evidence says works

### 4.1 Techniques with real support

| Technique | Evidence | How to implement in the assistant |
|---|---|---|
| **Vary sentence rhythm** | Burstiness is the core signal (§1.1, §3.2); human SD ≈2× AI in vendor measurement | Compute sentence lengths; flag runs of ≥4 sentences within ±3 words of each other; suggest splitting one and merging two. Do not "randomise" — make the short sentence carry the claim. |
| **Add concrete specifics** | LLMs regress to the generic mean, dropping statistically rare facts ([Wikipedia §Regression to the mean](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)) | Prompt for numbers, units, dates, named methods, sample sizes, citations with page numbers. One specific per paragraph does more than any synonym swap. |
| **Paraphrase structurally, not lexically** | DIPPER-style rewriting collapses detectors (26% accuracy in Weber-Wulff; 99.8→9.7% for watermarks). Synonym substitution alone leaves GPTZero at **64% TPR** on academic text ([DAMAGE](https://arxiv.org/pdf/2501.03437)) | Rewrite at the clause/sentence level: change what is the subject, merge or split sentences, convert nominalisations to verbs. |
| **First person where the genre allows** | Academic writing in most humanities/reflective genres accepts "I argue"; methods sections accept "we measured" | Offer "I argue / I show / we tested" alternatives only when the user's genre permits; never in a journal-style impersonal methods section. |
| **Contractions where register allows** | Register-appropriate, not a detector trick | Enable for blogs/reflections/personal statements; disable for lab reports and formal essays. |
| **Natural, uneven hedging** | Uniform hedging is itself a tell | Vary strength: "proves" for what is proven, "suggests" for a single small study, "may" only where genuinely uncertain. |
| **Cut formulaic transitions** | Transition density and sentence-initial "Additionally/Moreover" are documented markers ([Wikipedia §AI vocabulary](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)) | Delete the transition and let the logic carry; or replace with a content link ("Because X holds only at 4 K, …"). |
| **Prefer "is/are" to "serves as/represents"** | Copula avoidance is a listed tell | Direct rewrite of the verb. |
| **Delete significance tails** | Participle tails are the top syntactic tell | Drop ", highlighting the importance of…" and state the consequence instead. |

### 4.2 What the bypass-tool market claims, and what it measures

- **19 humanizers/paraphrasers audited** by Pangram Labs (DIPPER, QuillBot, Grammarly, Undetectable AI,
  StealthGPT, WriteHuman, Phrasly, HIX Bypass, Humbot, Twixify, Surfer SEO, …)
  ([DAMAGE, arXiv:2501.03437](https://arxiv.org/pdf/2501.03437)). Findings: three quality tiers; the worst
  inject hallucinated citations and garbage tokens (`CGSizeMake pp 18-23`); the best preserve tone and level.
- **Effectiveness varies enormously by detector.** On academic text, TPR @ 5% FPR, paraphrase / synonym attack:
  **GPTZero 64.0% / 61.0%**, **Binoculars 80.3% / 43.5%**, Pangram's DAMAGE **93.0% / 97.0%**. So
  "humanizers defeat detectors" is true for weak/legacy detectors and false for a detector trained on
  humanizer output.
- **Watermarks are trivially removed**: SynthID **87.6% → 5.4%** TPR @5% FPR after one DIPPER paraphrase.
- **Adversarial optimisation beats static detection.** AuthorMist (RL with detector APIs as reward) reports
  **78.6–96.2% attack success** against GPTZero, Winston, Originality and Sapling with semantic similarity
  **>0.94** ([arXiv:2503.08716](https://arxiv.org/html/2503.08716v1)).
- **Detection strikes back.** Turnitin's August 2025 release added "AI bypasser" detection, and its 2026
  releases keep raising recall. The UK's *Times* style coverage and Turnitin's own notes make the arms race
  explicit ([Turnitin release notes](https://guides.turnitin.com/hc/en-us/articles/28294949544717-AI-writing-detection-model)).

### 4.3 Limits — read these before building any "humanize" button

1. **Meaning drift.** Humanizers rewrite content, not just style: added sentences, deleted caveats,
   fabricated references (§4.2). For a student's lab report this is a correctness bug, not a style fix.
2. **Quality degradation.** Lower-tier tools produce ungrammatical text that a human marker notices
   instantly — worse than being flagged.
3. **It does not generalise.** Any fixed transformation is a new distribution that the next detector
   trains on. AuthorMist needed detector APIs in the loop; a static rule set cannot keep up.
4. **It can *increase* risk for ESL writers.** If the rewrite simplifies vocabulary (the common failure
   mode of "make it sound human"), it moves the text toward the low-perplexity region that produced the
   61.3% FPR in the first place.
5. **Short texts cannot be judged.** Under 300 words Turnitin will not score; several tools suppress
   low-confidence output. A "100% human" badge on a paragraph is meaningless.

### 4.4 Ethical position (and the controversy)

- **The controversy is about intent, not technique.** "AI humanizer" services are marketed to students as
  detection-evasion (§4.2: "primarily marketed at students, who can use these tools to effectively cheat").
  Universities treat concealment of AI use as misconduct independent of whether detection succeeds.
- **Detection-based enforcement is itself contested.** Liang et al. recommend against using detectors in
  evaluative settings at all, especially for non-native speakers, and note the "presumption of guilt"
  effect; Weber-Wulff et al. conclude the tools "should not be used in academic settings"; a 2025
  *Information* review reaches the same conclusion on effectiveness and ethics
  ([MDPI](https://www.mdpi.com/2078-2489/16/10/905)).
- **The defensible product line:** revise for clarity, specificity, rhythm and voice; show the writer what
  changed and why; never promise a detector score, never advertise evasion, never output a probability that
  a text "is AI". Frame everything as craft. That is also what actually improves the writing, which is the
  stated purpose of the assistant.

---

## 5. Detector APIs and free web tools

Prices/limits verified against vendor docs and pricing pages on 2026-10-28. Vendors change these often;
treat as a snapshot.

### 5.1 Commercial APIs

| Tool | Endpoint | Auth | Input limit | Price | Free tier | Notes |
|---|---|---|---|---|---|---|
| **GPTZero** | `POST https://api.gptzero.me/v2/predict/text` (also `/v2/predict/files`, `/v3/ai/patterns/stream`, `/v3/usage-stats`) | `x-api-key` header | **150,000 characters** per request on API plans; files ≤250/request, ≤50 MB each | Consumer: Free 10k words/mo; Essential **$14.99/mo** ($8.33 annual, 150k words); Premium **$23.99** ($12.99 annual, 300k); Professional **$45.99** ($24.99 annual, 500k + API) | 10,000 words/month | Returns document, paragraph and sentence probabilities + `document_classification` (HUMAN_ONLY/MIXED/AI_ONLY) + `confidence_category`. Non-English auto-routed to multilingual model. Vendor: 96.5% on mixed docs, <1% FPR, 1.1% TOEFL FPR. ([docs](https://docs.gptzero.me/api-reference), [developers](https://gptzero.me/developers)) |
| **Originality.ai** | `POST https://api.originality.ai/api/v1/scan/ai` (plus `/scan`, `/batch-scan`, `/scan-url`, `/credit-balance`) | `X-OAI-API-KEY` header | No API word minimum; accuracy degrades **below 100 words** | **1 credit = 100 words**; AI-only 1 credit/100 words, AI+plagiarism 2 credits/100 words. Pro **$14.95/mo** (2,000 credits), Enterprise **$179/mo** (15,000 credits) | Web only: **3 scans/day, 2,000 words/scan**, no account | Credit-based; credits expire monthly. Vendor 99%+ at <3% FPR; independent EFL study: **0.69 accuracy**. ([pricing](https://originality.ai/pricing), [endpoint guide](https://www.eyesift.com/blog/ai-detector-api)) |
| **Copyleaks** | `POST https://api.copyleaks.com/v2/writer-detector/{scanId}/check` | Authorization header with a Bearer token obtained from the login endpoint | Body: `text`, `sandbox`, `explain`, `sensitivity` (1–3) | **1 credit = 250 words**; Personal **$13.99/mo** = 1,200 credits (~300k words); Pro **$74.99/mo** = 12,000 credits (~3M words) | Limited trial credits | Returns `classification` (2 = AI), `probability`, char/word spans, `summary.human/ai`. Async webhook pattern supported. ([docs](https://docs.copyleaks.com/reference/actions/writer-detector/check)) |
| **Sapling** | `POST https://api.sapling.ai/api/v1/aidetect` | `key` in JSON body (32-char) or Bearer | **200,000 characters** per request | **$25/mo** (or $12/mo annual) for AI detector up to **100,000 characters/check**; metered API available | Free trial: **50,000 characters/24h**, **250,000 characters/month**; 402 when exhausted | Returns `score` 0–1, per-sentence `sentence_scores`, and `token_probs` for heatmaps; two model versions (`20240606`, `20251027`). Documents its own false-positive caveat explicitly. ([docs](https://sapling.ai/docs/api/detector), [rate limits](https://sapling.ai/docs/rate_limits)) |
| **Winston AI** | REST, Bearer token (see `docs.gowinston.ai`) | Bearer | 200,000 characters/scan on paid tiers | **1 credit per word** (AI), 2 credits/word (plagiarism); Essential **$18/mo** (100k credits), Advanced **$29** (200k), Elite **$49** (500k) | **2,000 credits / 14-day trial**, no card | Credits ≈ words, so a 1,500-word essay costs 1,500 credits. Advertises 99.98% accuracy (vendor). ([pricing](https://gowinston.ai/pricing), [docs](https://docs.gowinston.ai/api-reference/introduction)) |
| **ZeroGPT** | `POST https://app.zerogpt.net/api/v1/text/detect` | Authorization header with a Bearer key beginning `zg_live_` | **15,000 characters** per request | Pro monthly includes **500,000 API words/mo**; pay-as-you-go packs after | **No API on free plan** (and none on annual Pro) | Rate limits: **120 req/min per IP** and **300 req/min per key**; 429 + `Retry-After`. Returns `verdict` (ai/human), `ai_score` 0–100 (**not** a probability), `confidence_tier`, `calibration_status`. ([docs](https://zerogpt.net/api-integration)) |

**Free web tools without a usable public API**

| Tool | Free allowance | API? |
|---|---|---|
| **ZeroGPT** (web) | Unlimited paste checks, ~15k chars | Web free; API is paid Pro only |
| **QuillBot AI Detector** | **1,200 words/scan, 6 scans/day** | No public API ([QuillBot](https://quillbot.com/ai-content-detector)) |
| **GPTZero** (web) | 10,000 words/month | API on Professional+ |
| **Sapling** (web) | Free detector page, no account | Yes (see above) |
| **CopyLeaks** (web) | Trial credits only | Yes |
| **Winston AI** (web) | 2,000 credits/14 days | Yes |

### 5.2 If we call a detector from the product

- **Cost per 1,000-word essay**: GPTZero ≈ 1 Premium scan (300k words/mo ≈ 300 essays at $23.99 →
  **~$0.08/essay**); Originality 10 credits (**~$0.075** at Pro rates); Copyleaks 4 credits
  (**~$0.05**); Sapling ~10k characters ≈ 1,600 words (**~$0.05** at the third-party-reported $0.005/1,000-char metered rate); Winston 1,000 credits
  (**~$0.18** at Essential). ZeroGPT is the cheapest per word but the least validated.
- **Latency/limits matter more than price** for an interactive editor: Sapling's 200k-char synchronous call
  and GPTZero's 150k are workable; Copyleaks is asynchronous (submit + webhook/poll), which changes the UX.
- **Do not put detector output in the UI as a number.** Given §2, a percentage invites exactly the
  over-trust the literature warns about. If we must show something, show *which sentences* and *why*
  (lexical tells, rhythm) and label it "style signal — not evidence of authorship".

---

## 6. Concrete implications for the assistant

1. **Score style, not authorship.** Output a *style* report: AI-vocabulary density per 100 words,
   sentence-length SD, share of sentences starting with a transition, count of participle tails, count of
   copula-avoidance constructions. No "AI probability".
2. **Density thresholds, not single hits.** One `crucial` is normal academic English. Flag when
   ≥3 distinct severity-3 items appear in 150 words, or one item repeats ≥3 times.
3. **Never penalise simplicity.** Suppress all suggestions that reduce lexical diversity or shorten
   sentences uniformly; those push EFL writers toward the low-perplexity region that triggers false
   positives (Liang et al.).
4. **Offer rewrites, not synonyms.** Every suggestion should be a full-clause rewrite or a deletion.
   Synonym swaps are the least effective humanization technique measured (GPTZero still 64% TPR).
5. **Refuse the framing.** No "pass Turnitin", no "100% human", no bypass marketing. Explain the ethics
   honestly and point to the writing benefit.
6. **Version the word list.** Maintain `phrases.json` with a model-era tag so 2023 tells (`delve`,
   `tapestry`) do not crowd out 2026 tells (`emphasizing`, `showcasing`, `multifaceted`, `leverage`).
7. **Minimum length gate.** Refuse to score <250–300 words, matching Turnitin's floor.

---

## 7. Sources

**Peer-reviewed / preprints**
- Liang, Yuksekgonul, Mao, Wu, Zou (2023). *GPT detectors are biased against non-native English writers.* Patterns 4(7):100779. https://pmc.ncbi.nlm.nih.gov/articles/PMC10382961/
- Weber-Wulff, Anohina-Naumeca, Bjelobaba, Foltýnek, Guerrero-Dib, Popoola, Šigut, Waddington (2023). *Testing of detection tools for AI-generated text.* Int J Educ Integr 19:26. https://link.springer.com/article/10.1007/s40979-023-00146-z
- Sadasivan, Kumar, Balasubramanian, Wang, Feizi (2024). *Can AI-Generated Text be Reliably Detected?* TMLR. https://arxiv.org/abs/2303.11156
- Gehrmann, Strobelt, Rush (2019). *GLTR: Statistical Detection and Visualization of Generated Text.* ACL demo. https://par.nsf.gov/servlets/purl/10393945
- Kirchenbauer, Geiping, Wen, Katz, Miers, Goldstein (2023). *A Watermark for Large Language Models.* ICML. https://arxiv.org/abs/2301.10226
- Hans et al. (2024). *Spotting LLMs With Binoculars.* ICML. https://dl.acm.org/doi/10.5555/3692070.3692768
- Mitchell et al. (2023). *DetectGPT.* https://www.alphaxiv.org/abs/2301.11305
- Kobak, González-Márquez, Horvát, Lause (2024). *Delving into ChatGPT usage in academic writing through excess vocabulary.* https://arxiv.org/html/2406.07016v1
- Juzek & Ward (2025). *Why Does ChatGPT "Delve" So Much?* https://arxiv.org/html/2412.11385v1
- Perkins, Roe, et al. (2024). *Simple techniques to bypass GenAI text detectors.* IJETHE 21:45. https://link.springer.com/article/10.1186/s41239-024-00487-w
- Cheng, Lin, Reedy, et al. (2025). *Ability of AI detection tools and humans to accurately identify different forms of AI-generated written content.* Adv Simul 10:66. https://pmc.ncbi.nlm.nih.gov/articles/PMC12752165
- Masrour, Emi, Spero (2025). *DAMAGE: Detecting Adversarially Modified AI Generated Text.* https://arxiv.org/pdf/2501.03437
- *AuthorMist: Evading AI Text Detectors with Reinforcement Learning* (2025). https://arxiv.org/html/2503.08716v1
- *Evaluating the accuracy and reliability of AI content detectors in academic contexts* (2026). IJEI. https://link.springer.com/article/10.1007/s40979-026-00213-1
- Pangram 4 Technical Report (2026). https://arxiv.org/html/2607.27183v1
- *Evaluating the Effectiveness and Ethical Implications of AI Detection Tools in Higher Education* (2025). Information 16(10):905. https://www.mdpi.com/2078-2489/16/10/905

**Vendor / documentation**
- GPTZero: https://docs.gptzero.me/api-reference · https://gptzero.me/developers · https://gptzero.me/pricing · https://gptzero.me/news/perplexity-and-burstiness-what-is-it · https://support.gptzero.me/articles/9585228410-how-do-i-interpret-burstiness-or-perplexity
- Turnitin: https://guides.turnitin.com/hc/en-us/articles/28294949544717-AI-writing-detection-model
- Originality.ai: https://originality.ai/pricing · https://originality.ai/blog/ai-accuracy · https://docs.originality.ai/originality-ai-api-v1
- Copyleaks: https://docs.copyleaks.com/reference/actions/writer-detector/check · https://copyleaks.com/pricing
- Sapling: https://sapling.ai/docs/api/detector · https://sapling.ai/docs/rate_limits · https://sapling.ai/pricing
- Winston AI: https://docs.gowinston.ai/api-reference/introduction · https://gowinston.ai/pricing
- ZeroGPT: https://zerogpt.net/api-integration
- QuillBot: https://quillbot.com/ai-content-detector
- Pangram on false positives (Turnitin 0.51% figure): https://www.pangram.com/blog/all-about-false-positives-in-ai-detectors

**Community field guide (aggregates the peer-reviewed lists)**
- Wikipedia: Signs of AI writing — https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing

---

## 8. Artifacts

- `data/phrases.json` — **162-entry** phrase dictionary, `[{phrase, severity (1–3), alternatives[]}]`.
  Severity rubric: **3** = strong tell, flag on a single occurrence in student prose; **2** = flag when it
  clusters (≥2 distinct items in ~150 words) or repeats; **1** = only meaningful at high density
  (transitions, intensifiers). Distribution: 71 × severity 3, 75 × severity 2, 16 × severity 1; mean 3.2
  alternatives per entry. Match case-insensitively against phrase substrings; all entries are plain text
  (no ellipses/regex needed). Keep the file ordered by category rather than alphabetically so related
  tells stay adjacent for review.
