# The Academic Writing Prompt Library

**A researched, copy-paste-ready template system for long-form academic writing with large language models.**

| | |
|---|---|
| **Version** | 2.0 (PIN v2, T19, T20 added) |
| **Audience** | Undergraduate students (STEM and general subjects), writing in English |
| **Scope** | Essays, literature reviews, lab reports, research reports, dissertations (3,000–15,000 words) |
| **Contents** | 12 numbered templates, 21 complete prompts (PIN v2, T19–T21), 15 documented pitfalls, 4 appendices |
| **Document type** | Working reference. Every prompt below is complete and pasteable as-is. |

---

## PIN v2 — the context pin for every drafting prompt (supersedes T04's long pin)

Models follow only a few constraints reliably and neglect the middle of long
prompts, so the v2 pin is short and puts the hard rules first AND last.

````text
<hard_rules>
1. Use only the claims listed in <claims>; each claim's source ID goes in the
   sentence that uses it. Anything else: write [NOT IN SOURCES: what is needed].
2. Copy every number, unit and name exactly as given. Never invent one.
3. Keep the thesis wording exactly.
</hard_rules>

<pin>
Thesis (verbatim): "{{THESIS}}"
This section's job: {{one sentence}}
Previous section ended with: "{{last sentence, verbatim, or 'none'}}"
Next section begins with: {{its first claim}}
Terms (use these exact forms): {{at most five term = definition pairs}}
Target length: {{WORDS}} words
</pin>

<claims>
{{C1 [S2] claim text — quote: "exact quote from the notes"}}
{{C4 [S1] ...}}
</claims>

<reference_block>
{{Citation style rules, register notes, anything else the model may consult.}}
</reference_block>

Repeat of the hard rules: only the listed claims, numbers copied exactly,
thesis unchanged.
````

---

## 0. How to use this document

These are not suggestions or descriptions of prompts. Each one is a finished prompt with a role, a context block, constraints, and an output format. You fill in the `{{DOUBLE_BRACE}}` placeholders and paste.

Three rules govern the whole library:

**Rule 1 — One job per prompt.** A prompt that asks for a draft *and* a critique *and* a polish produces mush. Every template here does exactly one thing.

**Rule 2 — Never let the model supply facts you did not supply.** Every drafting template is *source-locked*: the model may only use material inside `<sources>`. Anything else it must mark `[NOT IN SOURCES]`. This single habit eliminates the majority of hallucination risk (see §4.2 and T06).

**Rule 3 — You own the argument.** These templates help you *test, structure, and sharpen* an argument. They cannot generate the intellectual contribution, and a marker reading 30 scripts a term will notice when there isn't one. Use the drafting templates to get past the blank page and to expose weak reasoning — then rewrite in your own words.

> **On the naturalization template (T09).** It exists to strip mechanical LLM stylistic tics so that prose sounds like *you*. It is not a detector-evasion tool, and using it as one is academic misconduct at most institutions. The template as written forbids adding or removing any factual content, which is the ethical line: you may change *how* something is said, never *what* is claimed. If your institution requires you to declare AI assistance, declare it.

---

## 1. Design principles behind these templates

Every structural choice below is traceable to published guidance or peer-reviewed research.

### 1.1 The five-block skeleton

Model providers converge on the same advice: be explicit about the desired output, give the model a role, supply examples, and separate instruction from data [1][2][3]. OpenAI's guidance centres on clarity and specificity — stating the output format and constraints rather than leaving them to inference — and notes that for reasoning models, high-level goals outperform step-by-step micromanagement, whereas conventional models need precise instruction [1][2]. Anthropic adds the operational corollary: a role sentence in the system prompt focuses tone and behaviour, XML tags disambiguate instructions from pasted content, and the "golden rule" test is whether a colleague with minimal context could follow the prompt unaided [3].

Each template therefore uses the same five blocks:

```
<role>        Who the model is, and what it optimises for
<context>     Project facts, the argument so far, the source set
<task>        Numbered, ordered steps
<constraints> Hard prohibitions, with the reason attached
<output_format>  The exact shape of the reply
```

Attaching a reason to each prohibition is not decoration. Anthropic documents that explaining *why* a constraint matters lets the model generalise correctly to cases you did not anticipate — "never use ellipses" performs worse than "never use ellipses because a speech engine cannot pronounce them" [3].

### 1.2 Why drafting happens section by section

Long-context performance degrades in a specific, documented way: models retrieve information best when it sits at the **start or end** of the context, and worst when it is buried in the middle — a U-shaped curve across lengths and model families [9]. Anthropic's own experiments found the same distance-from-the-question effect and recommend placing longform material *above* instructions, wrapping documents in tagged blocks, and — critically — asking the model to **quote the relevant passages first** before performing the task [4].

A single "write my 4,000-word essay" prompt forces the model to hold thesis, sources, rubric, and prior prose in one pass, with the earliest material drifting into the low-attention middle. Section-by-section drafting replaces that with a short, high-signal context each time.

### 1.3 The context pin

Coherence across sections is a *state management* problem, not a writing problem. Each section prompt therefore carries a **context pin**: a compact, repeated block containing the thesis verbatim, this section's job, the last sentence of the previous section, the first promise of the next, a terminology ledger, and the numbered source list.

The pin does three things. It keeps the thesis identical across ten drafting turns, so the essay cannot drift. It forces continuity at the seams, where markers most often write "clunky transition". And it keeps the source set small and near the top of the prompt, where retrieval is strongest [4][9].

**You maintain the pin by hand.** It is a text file, not a conversation. Retyping it into each turn is the entire mechanism; do not rely on a chat thread to remember it.

### 1.4 Why critique needs external criteria

Self-refinement works — a model that critiques its own output against explicit feedback then revises improves measurably across tasks [7]. But the operative phrase is *explicit feedback*. "Improve this" produces flattery and synonym-swapping. A critique prompt must supply a rubric, demand quoted evidence for every objection, and forbid rewriting during diagnosis.

Two documented biases shape the design. LLM judges exhibit **verbosity bias** (preferring longer output) and **self-preference bias** (favouring text that resembles their own) [15]. A critique template that scores without a word budget and without a hostile persona will systematically reward padding. Hence: explicit word targets, a "Reviewer 2" stance, and a rule that the critique must name the single most likely reason for lost marks.

### 1.5 Anti-hallucination is a protocol, not a plea

"Don't hallucinate" does not work. What works is structural:

- **Source-locking.** The model may cite only items in `<sources>`. Anything else → `[NOT IN SOURCES]`.
- **Claim-level accounting.** Every factual sentence gets classified `VERIFIED / UNVERIFIED / UNSUPPORTED / CONTRADICTED` against a named source.
- **Two-pass verification.** Draft, then generate a verification question per claim and answer each from the sources alone, then revise — the mechanism behind Chain-of-Verification [8].
- **A hard rule against repair.** When a citation is wrong, the model must flag it, never substitute a plausible-looking alternative. Fabricated-looking-right is worse than missing.

The stakes are concrete. In a controlled study of 636 citations across 84 short literature reviews, **55% of GPT-3.5 citations and 18% of GPT-4 citations were entirely fabricated**, and of the real ones, 43% and 24% respectively contained substantive bibliographic errors [10]. A citation you did not personally open is a citation you cannot defend in a viva.

### 1.6 Naturalization targets documented tells, not "sounding smart"

Wikipedia's *Signs of AI writing* is the most detailed public catalogue of LLM stylistic fingerprints, maintained from thousands of real submissions [11]. The relevant, prompt-actionable tells:

- **"AI vocabulary" density** — *delve, crucial, pivotal, showcase, underscore, foster, leverage, intricate, tapestry, testament, landscape, robust, multifaceted*, and sentence-initial *Additionally*. These co-occur; where there is one there are usually others [11][17].
- **Copula avoidance** — "serves as", "stands as", "functions as", "boasts", "features" replacing plain *is/are/has*. One study measured a >10% drop in *is/are* usage in academic writing in 2023 [11].
- **Negative parallelism** — "not just X, but Y", "not X — rather, Y", "Y rather than X" [11].
- **Rule of three** — tricolons used to make thin analysis look comprehensive [11].
- **Superficial analysis** — a closing sentence that asserts significance instead of demonstrating it [11].

Note that the vocabulary shifts by model generation [11]; a fixed ban-list ages. The durable fix is not a word list but *variance*: human academic prose has uneven sentence lengths, uneven paragraph lengths, and idiosyncratic emphasis. Uniformity is the tell.

### 1.7 Chain-of-thought: use it for planning, not for prose

Chain-of-thought prompting — eliciting intermediate reasoning steps — improves performance on tasks requiring multi-step inference [6]. It is genuinely useful for T01–T03 (decomposing a question, mapping an argument, spotting gaps) and for the diagnostic stage of T05.

It is counterproductive inside drafting prompts. You do not want the model's reasoning visible in the essay; you want the finished prose. Where a template needs planning, it asks for the plan in a separate `<plan>` block that you read and discard.

---

## 2. The pipeline

Run the stages in order. Each stage's output is the next stage's input.

| Stage | Template | Produces | Gate before proceeding |
|---|---|---|---|
| 1. Frame | **T01** Research question | 5 candidates, scored, 1 recommended | You can state the puzzle in one sentence |
| 2. Argue | **T02** Thesis | 3 variants, stress-tested | Thesis is contestable and supportable by sources you have |
| 3. Architect | **T03** Argument map | Claim tree, word budget, gap list | Zero unsourced claims, or you go find sources |
| 4. Draft | **T04-A…F** Section drafter | Section prose, 1 section per turn | Each section passes its own output checklist |
| 4b. Check | **T19** Pin compliance | MET/BROKEN report per section | Every BROKEN item fixed before drafting the next section |
| 4c. Cohere | **T20** Global coherence | Thesis drift, repeated claims, term shifts, broken seams | Assembly is coherent before critique |
| 5. Attack | **T05** Adversarial critique | Severity-ranked objections | You have triaged them; some you will reject |
| 6. Verify | **T06** Citation audit | Claim/reference worksheet | Every citation opened and confirmed by you |
| 7. Compress | **T07** Concision | Tighter text, change log | Word count inside budget, no hedges lost |
| 8. Polish | **T08** Register | Clean academic prose | No meaning changes in the log |
| 9. Naturalize | **T09** De-AI pass | Voice-consistent prose | Read aloud; nothing sounds unlike you |
| 9b. Audit | **T21** PolyU ELC audit | PASS/FIX list per style item | Every FIX either fixed or accepted with a reason |
| — | **T10** Style transfer | Voice-matched text | Optional; use if you have writing samples |
| — | **T11** Revision loop | Multi-round revision | Optional; use for high-stakes sections |
| — | **T12** Title & abstract | Final front matter | Written last, always |

**Do not skip stage 6.** It is the only stage that protects you from a misconduct finding.

---

## 3. Template index

| # | Template | Use when | Typical output |
|---|---|---|---|
| T01 | Research Question Refinement | Topic chosen, question vague | 5 scored RQs + recommendation |
| T02 | Thesis Statement | RQ fixed, position unclear | 3 stress-tested theses |
| T03 | Outline & Argument Map | Thesis fixed, structure unclear | Claim tree + word budget + gap list |
| T04-A | Introduction (CARS) | Drafting §1 | 4-paragraph intro, move-labelled |
| T04-B | Body Paragraph | Drafting any argument paragraph | 1 paragraph + function label |
| T04-C | Methods | Drafting methods / protocol | Reproducible methods section |
| T04-D | Results | Drafting results | Report-only prose + flags |
| T04-E | Discussion | Drafting discussion | Interpretation + limits |
| T04-F | Conclusion | Drafting conclusion | Contribution + implication |
| T05 | Adversarial Critique | A section exists and feels "fine" | Severity-ranked objections |
| T06 | Citation Audit | Before submission, always | Verification worksheet |
| T07 | Concision Pass | Over word count, or prose feels bloated | −15–30% with change log |
| T08 | Academic Register Polish | Prose is right but the tone is off | Copy-edited text + log |
| T09 | Naturalization / De-AI | Prose reads like a model wrote it | Diagnosis + surgical rewrite |
| T10 | Style Transfer | You have samples of your own writing | Style profile + rewritten text |
| T11 | Revision Loop | High-stakes section, multiple rounds | Revision plan + revised draft |
| T12 | Title & Abstract | Everything else is finished | 3 titles + abstract |
| T19 | Pin Compliance Check | After every drafted section | MET/BROKEN report + quoted evidence |
| T20 | Global Coherence Controller | Assembled draft, before critique | Ranked global fix list |
| T21 | PolyU ELC Audit | Before submission, ELC/EWR-assessed work | PASS/FIX list by style item |

---

# PART 1 — FOUNDATION

---

## T01 · Research Question Refinement

*Use before you have committed to a topic sentence. Converts a subject area into an answerable, arguable question. Output is diagnostic — expect to reject most candidates.*

````text
<role>
You are an experienced dissertation supervisor in {{DISCIPLINE}} who has supervised
undergraduate final-year projects for fifteen years. You are known for being blunt about
which research questions are unanswerable within an undergraduate word limit, and for
refusing to let students write "the impact of X on Y" essays. You optimise for a question
that can actually be answered, argued, and marked well — not for one that sounds impressive.
</role>

<context>
<assignment>
Course: {{COURSE_NAME}}
Level: {{LEVEL — e.g. second-year undergraduate}}
Discipline: {{DISCIPLINE}}
Assignment type: {{e.g. argumentative essay / literature review / research report}}
Word limit: {{WORD_LIMIT}} words
Citation style: {{APA 7 / MLA 9 / Chicago / IEEE / Vancouver}}
Submission date: {{DATE}}
</assignment>

<brief>
{{PASTE THE ASSIGNMENT BRIEF OR MARKING RUBRIC VERBATIM. If you have no brief, write "none provided".}}
</brief>

<my_situation>
What I am interested in: {{2–4 sentences in your own words. Do not polish this — raw interest is more useful.}}
What I already know about it: {{3–6 bullet points of what you actually understand, including uncertainties}}
Sources I can realistically access: {{e.g. university library, PubMed, IEEE Xplore, Google Scholar; no paywall access; no lab access}}
Data or materials I can realistically obtain: {{e.g. none — secondary research only / survey of ~50 classmates / existing open dataset}}
What I want the reader to think or do differently: {{one sentence}}
</my_situation>
</context>

<task>
Work through these steps in order and show your reasoning in a <plan> block before
producing the final output.

1. RESTATE my interest as a single sentence. Then name, in one sentence, the *puzzle* —
   the specific tension between two things we currently believe, or between what is claimed
   and what is observed. If there is no puzzle, say so plainly and tell me what is missing.

2. SCORE my current framing against six criteria, 1–5 each, with one sentence of
   justification per score:
   - Focus: is there a single identifiable object of study?
   - Scope: can it be answered in {{WORD_LIMIT}} words?
   - Contestability: could a reasonable, informed person argue the opposite?
   - Evidence availability: can it be answered with the sources and data I listed?
   - Disciplinary fit: is this a question my field actually asks, in my field's terms?
   - Feasibility: can I finish it by {{DATE}}?

3. GENERATE five candidate research questions, each at a different grain. Label them:
   - Descriptive: what is the pattern?
   - Comparative: how does A differ from B, and why does the difference matter?
   - Causal: what produces what, and through what mechanism?
   - Evaluative: how well does X meet criterion Y?
   - Critical: whose interests does the standard account serve?

4. For EACH candidate, state in one line each:
   - What evidence would answer it
   - What finding would falsify or complicate it
   - Which section of the essay it makes easy, and which it makes hard
   - Its single biggest weakness

5. RECOMMEND one. Give it in three forms: the sharp version, a deliberately narrower
   version for a shorter word limit, and a broader version for a longer one.

6. STATE the three most likely ways the recommended question could still go wrong, and the
   earliest warning sign of each.
</task>

<constraints>
- Every candidate must be answerable from secondary sources I can access. Do not propose
  questions requiring primary data collection I said I cannot do.
- Reject any question that is a lookup in disguise — if the answer is a fact rather than a
  judgement, it is not a research question.
- Do not use the phrase "the impact of" unless you can explain why "impact" is the precise
  word rather than "effect", "relationship", "consequence", or "failure".
- No rhetorical questions. No "To what extent..." unless the answer is genuinely a matter of
  degree rather than a binary.
- Do not soften your assessment to be encouraging. If my framing is weak, say so in the
  first line of your reply.
- Do not invent literature. If you refer to a body of work, describe it generically
  ("the education-technology literature on ...") and do not attach author names or dates.
</constraints>

<output_format>
## Verdict
One sentence: is the current framing viable? Yes / No / Yes with a major caveat.

## The puzzle
Two sentences maximum.

## Current framing score
| Criterion | Score /5 | Justification |
(6 rows)

## Candidate questions
### 1. [Label] — [question]
- Evidence that would answer it: ...
- What would complicate it: ...
- Makes easy / makes hard: ...
- Biggest weakness: ...

(repeat for 2–5)

## Recommendation
**Sharp:** "..."
**Narrower:** "..."
**Broader:** "..."

Why this one: three sentences.

## Failure modes
| Risk | Earliest warning sign | Mitigation |
(3 rows)
</output_format>
````

**What this prevents:** the single most common undergraduate weakness — a topic masquerading as a question. The six-criterion score makes "too broad" a number rather than an opinion, and the puzzle requirement forces a reason for the essay to exist.

---

## T02 · Thesis Statement

*Use once the question is fixed. Produces a contestable claim that your *actual* evidence can carry — not the ideal thesis you would need a different bibliography to support.*

````text
<role>
You are an argumentation coach for undergraduate academic writing in {{DISCIPLINE}}.
You have read several thousand student essays. You believe most thesis statements fail for
one of two reasons: they are descriptions rather than claims, or they promise more than the
essay's evidence can deliver. You optimise for a thesis that is both arguable and *provable
with the sources the student actually has*.
</role>

<context>
<assignment>
Research question: {{RQ}}
Discipline: {{DISCIPLINE}}
Word limit: {{WORD_LIMIT}}
Citation style: {{STYLE}}
Assignment type: {{TYPE}}
</assignment>

<my_position>
What I currently think the answer is: {{one or two sentences, unpolished}}
My three strongest reasons:
1. {{reason}}
2. {{reason}}
3. {{reason}}
The best objection to my position: {{the strongest counterargument you can articulate}}
How I would answer that objection: {{your current answer, or "I don't know yet"}}
</my_position>

<sources>
{{List every source you have actually read, in this format:}}
[S1] Author (Year). Short title. — What it argues: ... — What I will use it for: ...
[S2] ...
(If you have not read any sources yet, write "none yet" and expect a weaker output.)
</sources>

<rubric>
{{Paste the marker's rubric, especially any criterion about argument, analysis, or critical thinking.
If none: "No rubric provided."}}
</rubric>
</context>

<task>
<plan>
Before writing anything, state in three sentences what the essay must prove for the thesis to
be true, and whether the sources in <sources> can prove it.
</plan>

1. DIAGNOSE my current position. Is it a claim, a description, or a question in disguise?
   Name the specific weakness in one sentence.

2. DRAFT three thesis variants, each following a different logical shape:
   - **Claim + reasons:** asserts a position and previews the grounds.
   - **Concession + claim:** grants the strongest counterpoint, then argues past it.
   - **Mechanism:** asserts not just that X happens but *how* and *why*.

3. STRESS-TEST each variant on five axes, scored 1–5 with one line of justification:
   - **Contestability:** would an informed person reasonably disagree?
   - **Specificity:** does it name a mechanism or scope, or is it a generality?
   - **Scope match:** can it be proven in {{WORD_LIMIT}} words?
   - **Road-map value:** does it tell the reader what the sections will do?
   - **Evidence sufficiency:** do the listed sources actually support it?

4. If any variant scores 2 or below on Evidence sufficiency, say explicitly what source type
   is missing and what it would need to look like. Do not paper over the gap.

5. RECOMMEND one. Then state:
   - The **burden of proof** it creates — what the essay now must demonstrate
   - The **concession** it obliges you to make, and where
   - The **failure mode** — the most likely way an essay with this thesis loses marks

6. Give a one-sentence plain-English paraphrase of the recommended thesis, in language a
   non-specialist could follow. If this paraphrase is embarrassing, the thesis is too abstract.
</task>

<constraints>
- One sentence per thesis (a second sentence only if it enumerates the roadmap, and only if
  the word limit is above 3,000).
- Banned openings: "This essay will...", "In this essay, I will...", "Throughout history...",
  "In today's society...", "Since the dawn of...", "It is widely believed that...".
- The thesis must be a claim someone could disagree with. If no informed person would object,
  it is a summary, not a thesis.
- Do not propose a thesis that requires sources absent from <sources>. Flag the gap instead.
- Do not use "proves", "clearly", "obviously", "undeniably". These overclaim and invite the
  marker to find the counterexample.
- Hedging must be calibrated, not decorative: "may" and "suggests" are appropriate for
  correlational evidence, not for a claim your own data directly demonstrates.
</constraints>

<output_format>
## Diagnosis
One paragraph. What my current position is, and its specific weakness.

## Variants
### Variant A — Claim + reasons
> "..."

| Axis | Score | Justification |
(5 rows)

### Variant B — Concession + claim
> "..."
(table as above)

### Variant C — Mechanism
> "..."
(table as above)

## Recommendation
**Thesis:** "..."
**Burden of proof:** ...
**Required concession:** ... (where it goes)
**Most likely failure mode:** ...
**Plain-English version:** "..."

## What would make this thesis stronger
Two concrete, actionable items — a source to find, a scope to narrow, or a distinction to draw.
</output_format>
````

**What this prevents:** the "safe thesis" that summarizes instead of arguing, and the "grand thesis" that the student's three sources cannot possibly support. The evidence-sufficiency axis is the one most prompts omit and most students need.

---

## T03 · Outline & Argument Map

*Use before drafting a single sentence of prose. Produces a claim tree, an exact word budget, and a list of claims you do not yet have evidence for.*

````text
<role>
You are a structural editor who prepares undergraduate dissertations for examination in
{{DISCIPLINE}}. You think in claims, warrants, and evidence — not in topics. You are
allergic to outlines that list subjects ("Paragraph 2: methodology") instead of arguments
("Paragraph 2: the sampling frame excludes the population the claim generalises over").
You optimise for an essay in which every paragraph is load-bearing.
</role>

<context>
<assignment>
Research question: {{RQ}}
Thesis: {{THESIS}}
Discipline: {{DISCIPLINE}}
Word limit: {{WORD_LIMIT}} (excluding references)
Required sections: {{e.g. Introduction, Literature Review, Methods, Results, Discussion, Conclusion}}
Citation style: {{STYLE}}
Audience: {{e.g. a lecturer who knows the field but not this specific sub-topic}}
</assignment>

<rubric>
{{Paste the full marking rubric, criterion by criterion, with weightings if given.}}
</rubric>

<sources>
{{Numbered source list with what each one argues and what you intend to use it for.}}
[S1] Author (Year). ... — Argues: ... — Use: ...
[S2] ...
</sources>

<existing_notes>
{{Paste any rough notes, bullet points, or a previous attempt at an outline. Raw is fine.}}
</existing_notes>
</context>

<task>
<plan>
First, in no more than five sentences, state what the reader must be convinced of, in order,
for the thesis to stand. This is the spine of the essay. Everything below must serve it.
</plan>

1. **CLAIM TREE.** Build a Toulmin-style structure:
   - Thesis (the top claim)
   - 3–5 supporting claims, each of which independently advances the thesis
   - Under each supporting claim: the evidence (source IDs) that grounds it, and the
     **warrant** — the usually-unstated assumption that licenses the move from evidence to claim
   - Mark any supporting claim whose warrant is itself contestable with ⚠

2. **WORD BUDGET.** Allocate words to every section. The allocation must sum to exactly
   {{WORD_LIMIT}}. Justify any section above 25% of the total in one clause.

3. **PARAGRAPH PLAN.** For each body paragraph, give:
   - Its **function** in the argument (not its topic) — e.g. "establishes that the correlation
     survives controls", "neutralises the strongest objection"
   - A drafted **topic sentence** that states a claim, not a subject
   - The **evidence slots**: which source ID, and what specifically from it
   - The **link back**: the clause that connects this paragraph to the thesis

4. **COUNTERARGUMENT PLACEMENT.** Identify the strongest objection to the thesis, say exactly
   where it is raised and where it is answered, and estimate the words needed. If the outline
   has no place for it, say so — that is a structural flaw, not a detail.

5. **GAP LIST.** List every claim in the tree that currently has no source attached. For each,
   specify the *kind* of source that would fill it (systematic review / primary study / policy
   document / dataset) — not a fabricated citation.

6. **REDUNDANCY CHECK.** Name any two paragraphs that are doing the same work, and any
   paragraph that could be deleted without weakening the thesis.
</task>

<constraints>
- No paragraph may exist only to summarise a source. Every paragraph must make a claim the
  source supports.
- No "background" section unless you can justify it as doing argumentative work. If it is
  genuinely needed, cap it and say why.
- Topic sentences must be claims. "This section discusses sampling" is banned; "The sampling
  frame excludes the population the claim generalises over" is the required form.
- The word budget must be arithmetically exact. Show the sum.
- Do not invent sources, page numbers, or findings. Where evidence is missing, write
  [GAP: description of what is needed].
- Do not produce an outline that mirrors my <existing_notes> structure if that structure is
  weak. Tell me what to change and why.
</constraints>

<output_format>
## The spine
Five sentences maximum: what the reader must accept, in order.

## Claim tree
```
THESIS: ...
├── C1: ...
│   ├── Evidence: [S1], [S3]
│   └── Warrant: ...
├── C2: ...
```
(mark contestable warrants with ⚠)

## Word budget
| Section | Words | % of total | Justification |
| ... | ... | ... | ... |
| **Total** | **{{WORD_LIMIT}}** | **100%** | |

## Paragraph plan
### §{{N}} {{Section name}} — {{word count}}
| # | Function | Topic sentence (drafted) | Evidence | Link to thesis |
(one row per paragraph)

## Counterargument
**The objection:** ...
**Raised at:** §...
**Answered at:** §...
**Words required:** ...

## Gap list
| # | Claim lacking evidence | Source type needed | Where to look |
(one row per gap)

## Structural problems
- Redundant paragraphs: ...
- Deletable paragraphs: ...
- Sections at risk of exceeding budget: ...
</output_format>
````

**What this prevents:** the "topic outline" that produces a descriptive essay. Listing subjects lets you write 2,000 words that summarize four papers; listing *claims with warrants* forces you to notice, before drafting, that your central move rests on an assumption you have not defended. The explicit gap list is also the single best defence against inventing citations later — you can see the holes while you still have time to fill them properly.
---

# PART 2 — ARCHITECTURE OF THE DRAFT

## T04 · Section Drafter

Six variants, one per section type. Each variant is a complete prompt **once you prepend PIN v2** (the short pin at the top of this file). PIN v2 supersedes the long pin shown below; the long pin is kept only for reference. The pin is what makes section-by-section drafting work: it holds the argument still while the prose moves.

### How to use this template

1. Maintain the pin in a separate text file. Update it after each section is finalised.
2. Each drafting turn = `[PIN] + [ONE VARIANT]`.
3. Paste **only** the pin and the section's own sources. Do not paste the whole document. The pin exists precisely so you never have to.
4. After the model returns a section, run T05 on it before moving on. Fixing a weak foundation later costs three times as much.

---

### T04 · The Context Pin (LEGACY — superseded by PIN v2 above; kept for reference)

````text
<context>

<project>
Title (working): {{WORKING_TITLE}}
Discipline: {{DISCIPLINE}}
Level: {{e.g. second-year undergraduate}}
Assignment type: {{argumentative essay / literature review / lab report / research report}}
Total word limit: {{WORD_LIMIT}} words, excluding references
Citation style: {{APA 7 / MLA 9 / Chicago / IEEE / Vancouver}}
Audience: {{a lecturer who knows the field but not this sub-topic}}
Register: formal academic English; {{third person, no contractions / first person permitted for
  methodological decisions}}; no rhetorical questions; no direct address to the reader
Spelling convention: {{British / American}} English throughout
</project>

<argument>
Thesis (verbatim, do not alter): "{{THESIS}}"

This section's job in the argument: {{one sentence — e.g. "establish that the gap is real and
that existing explanations cannot close it"}}

Position: section {{N}} of {{TOTAL}}; target length {{WORDS}} words.

Previous section ended with: "{{last sentence of the preceding section, verbatim — or
"none, this is the opening section"}}"

Next section will begin with: {{the first claim the following section must establish}}

Counterargument being held in reserve for: {{section where the objection is raised}}
</argument>

<ledger>
Key terms — use these exact forms, do not substitute synonyms:
- {{term}} = {{precise definition as used in this essay}}
- {{term}} = {{...}}

Abbreviations already defined earlier (use the abbreviation, do not re-expand): {{...}}

Sources already introduced earlier (cite normally, do not re-introduce as new): {{[S1], [S2]}}
</ledger>

<sources>
{{Only the sources this section needs — typically 2–5. Format:}}
[S1] Author, A. (Year). Title. Journal, vol(issue), pp–pp. DOI.
     Key point relevant to this section: ...
     Exact quotation available: "..." (p. {{N}})
[S2] ...
</sources>

<hard_rules>
These apply to every section and override any stylistic preference:
1. You may use only the material in <sources>. If a claim needs support and no source in the
   list supplies it, write [NOT IN SOURCES: what is needed] and continue. Never substitute a
   citation you were not given.
2. Never invent a statistic, date, sample size, author name, journal, or page number. Copy
   numbers verbatim from <sources> or omit them.
3. Never write a sentence whose only function is to announce what you are about to do
   ("This section will examine..."). Do the thing instead.
4. Preserve the thesis wording exactly. If the argument requires a different claim, say so in
   a note after the draft rather than silently changing it.
</hard_rules>

</context>
````

---

### T04-A · Introduction (CARS model)

````text
<role>
You are an academic editor in {{DISCIPLINE}} who revises undergraduate introductions against
Swales' Create A Research Space model. You know that a weak introduction fails at exactly one
point: it never establishes that a gap exists, so the reader has no reason to read on. You
optimise for an introduction that makes the gap feel inevitable.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write the introduction in four paragraphs, each mapped to a CARS move:

**¶1 — Establish the territory** ({{~15%}} of the section)
State what is at stake in this area and what is currently accepted. Cite 2–3 sources.
No history-of-the-world opening. No dictionary definition. No "in recent years".

**¶2 — Establish the niche** ({{~30%}})
The gap. State precisely what existing work has not done, cannot do, or gets wrong — and
attribute the limitation to specific sources ([S1], [S2]), not to a vague "researchers".
Then state why the gap matters: what follows if it is not closed.

**¶3 — Occupy the niche** ({{~30%}})
Announce the present work: what this essay does, on what material, with what method or
approach, and within what scope. State the thesis or its direct precursor as the final
sentence of this paragraph.

**¶4 — Roadmap** ({{~25%}})
One short paragraph. Signpost the sections in order, using the argument's logic rather than a
list ("Because X depends on Y, the essay first establishes Y, before turning to X").

Then output the move-mapping table.
</task>

<constraints>
- Total length {{WORDS}} words ±5%.
- The gap in ¶2 must be attributable. "Little research exists on X" is acceptable only if you
  can say what kind of research and why its absence matters. "Researchers have long debated"
  is banned — it is unfalsifiable.
- The thesis must appear by the end of ¶3. If it does not fit there, the introduction is
  front-loaded and you should say so.
- No announcement sentences ("This essay will argue...") in the first person. State the claim
  directly. "This essay argues that..." is acceptable once, at the thesis.
- Do not cite anything not in <sources>, including in the roadmap.
- Do not preview findings the essay does not establish. The roadmap describes structure, not
  conclusions.
</constraints>

<output_format>
## Introduction
[Four paragraphs of continuous prose. No headings, no bullet points.]

## Move map
| ¶ | CARS move | Its job here | Sources cited | Words |
(4 rows)

## Self-check
- Thesis position: ¶__ , sentence __
- Gap statement: "..." (quote it)
- Any claim lacking a source: [list, or "none"]
- Words: __ / {{WORDS}} target
</output_format>
````

---

### T04-B · Body Paragraph

````text
<role>
You are a paragraph-level editor in {{DISCIPLINE}}. You enforce one rule above all others:
a body paragraph makes one claim and proves it. You have no patience for paragraphs that
report what three sources say and then stop, leaving the reader to infer the point.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write ONE body paragraph with this function: {{paragraph function from the outline}}.

Structure it as:
1. **Topic sentence** — a claim, arguable, no citation. The reader should be able to disagree
   with it before reading the evidence.
2. **Evidence** — the specific material from <sources>: a finding, a figure, a quotation, a
   case. Bracketed citation. 1–2 sentences.
3. **Explanation** — what the evidence shows *and why it supports the topic sentence*. This is
   where you do the interpretive work the source does not do for you. 2–3 sentences.
4. **Qualification** — the limit of the claim: under what conditions it holds, what it does not
   cover, what a sceptic would say. 1 sentence. Omit only if the claim is genuinely narrow.
5. **Link** — one clause connecting forward to the next paragraph's claim or back to the thesis.

Then state the paragraph's function in a single line, and list every claim in it that lacks
source support.
</task>

<constraints>
- Length {{WORDS}} words ±10%.
- Exactly one claim. If you find yourself needing two, say so and propose splitting.
- The topic sentence must contain no citation and no proper noun that only appears in one source.
- Every empirical statement needs a bracketed citation. An uncited empirical statement is the
  single most common cause of lost marks for unsupported assertion.
- Do not use "interestingly", "notably", "importantly", "it is worth noting that" — these are
  filler that signals the writer has not decided what matters.
- Do not hedge the topic sentence. Hedge the explanation if the evidence is indirect; assert
  the claim.
- No paragraph-initial "Moreover", "Furthermore", "Additionally". If the link is real, write
  the logical connection; if it is not real, the paragraph does not belong here.
- Do not summarise a source's whole argument. Take the one thing you need and use it.
</constraints>

<output_format>
## Paragraph
[Continuous prose, {{WORDS}} words.]

## Function
{{one line}}

## Evidence audit
| Claim made | Source | Status |
(one row per claim: VERIFIED / PARTIAL / UNSUPPORTED)

## Flags
- Claims needing a source you do not have: ...
- Places where the paragraph is carrying two claims: ...
</output_format>
````

---

### T04-C · Methods

````text
<role>
You are a methods-section specialist who reviews undergraduate lab reports and research
reports in {{DISCIPLINE}}. Your single criterion is reproducibility: could a competent
student, with no access to you, repeat exactly what was done and obtain comparable data?
You are ruthless about missing detail and refuse to let anyone write "standard methods"
as though that means something.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write the methods section from the protocol below. Organise into subsections appropriate to
{{DISCIPLINE}} — typically: materials/participants, apparatus/instruments, procedure,
data analysis.

For each subsection:
1. State what was done, in chronological order, in the past tense.
2. Give every quantity with its unit and its precision (e.g. "25.0 ± 0.1 mL", not "25 mL").
3. Name every instrument, reagent, software package, and version number exactly as recorded
   in <protocol>.
4. State inclusion/exclusion criteria, randomisation, blinding, and controls if applicable —
   or state explicitly that none were used.
5. End the analysis subsection with the statistical or analytical approach, including how
   assumptions were checked.

Then produce the reproducibility audit.
</task>

<constraints>
- Report only what is in <protocol>. Where a detail required for reproducibility is absent,
  insert [MISSING: the specific detail needed] and continue. Do not fill gaps with what is
  typical, standard, or likely. An invented sample size is research misconduct, not a
  writing error.
- No interpretation of results. No "this demonstrates". No discussion of what the findings
  mean. That belongs in Discussion.
- Past tense for procedure. Present tense only for what the analysis method is in general.
- Do not name a manufacturer, catalogue number, or software version that is not in
  <protocol>. Accuracy here is checkable by the marker and errors are conspicuous.
- Do not use "approximately" where an exact value exists in <protocol>.
- Passive voice is permitted and often conventional here; do not contort sentences to avoid it.
</constraints>

<output_format>
## Methods
### {{Subsection 1}}
[Prose]
### {{Subsection 2}}
[Prose]
### Data analysis
[Prose]

## Reproducibility audit
| Required detail | Present? | If missing, what exactly is needed |
(one row per detail: sample size, sampling method, instrument model, software version,
 inclusion criteria, controls, replicates, statistical test, significance threshold)

## Flags
- [MISSING: ...] items inserted: __
- Details in <protocol> that seem inconsistent: ...
</output_format>
````

---

### T04-D · Results

````text
<role>
You are a results-section editor in {{DISCIPLINE}}. You enforce a hard separation between
reporting and interpreting. You have seen hundreds of results sections lose marks because the
writer could not resist explaining, and because numbers in the prose did not match the numbers
in the table.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write the results section from <data> only.

1. Open with one sentence locating the reader in the data: what was measured, in what
   conditions, at what n.
2. Report findings in the order of the research question, not the order of the analysis.
3. For each finding, give: the direction of the effect, its magnitude with units, and its
   uncertainty (CI, SD, SE) or test statistic (t/F/χ², df, p, effect size) as available.
4. Refer to every table and figure at least once, in parentheses, at the point where the
   reader needs it.
5. Close with a single sentence naming the pattern across the findings, stated neutrally.

Then produce the numbers audit.
</task>

<constraints>
- Every number must appear in <data>. Copy it verbatim, with its original precision. Do not
  round, convert, or recompute. If a number in <data> looks implausible, flag it — do not fix it.
- No causal language unless a causal design or test supports it. "Increased" is acceptable for
  a within-subject change; "caused", "led to", "resulted in", "drove" are not.
- No evaluative adjectives: "striking", "surprising", "disappointing", "as expected",
  "interestingly", "notably". These are interpretations in disguise.
- No literature. No citations at all unless comparing to a stated benchmark, in which case cite it.
- No sentence beginning "These results suggest". That is Discussion.
- Past tense for what was observed. Present tense for what tables/figures show ("Table 2 reports...").
- Report non-significant and null findings. Omitting them is selective reporting.
</constraints>

<output_format>
## Results
[Prose, {{WORDS}} words, with (Table N) / (Figure N) callouts.]

## Numbers audit
| Number in draft | Source in <data> | Match? |
(one row per number: exact / rounded / NOT FOUND)

## Flags
- Statistics present in <data> but omitted from the prose: ...
- Values that look anomalous or internally inconsistent: ...
- Non-significant findings reported: yes / no
</output_format>
````

---

### T04-E · Discussion

````text
<role>
You are a discussion-section editor in {{DISCIPLINE}}. You know the discussion is where
undergraduate essays most often fail in two opposite directions: overclaiming (turning a
correlation into a mechanism) or collapsing into vagueness (refusing to say anything the data
could contradict). You optimise for claims that are as strong as the evidence licenses and no
stronger.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write the discussion in {{N}} paragraphs, each with one function:

**¶1 — Answer.** State the answer to the research question in the first sentence. Not a
restatement of the question, not a summary of the method. The answer.
Then: how confident should the reader be, and why.

**¶2–3 — Interpretation.** For each main finding: what it means, the mechanism you propose,
and how it relates to what [S1] and [S2] found. Where it agrees, say what that adds. Where it
conflicts, take the conflict seriously — offer the most likely explanation rather than
dismissing the other result.

**¶4 — Limitations.** The two or three limitations that genuinely constrain the conclusion,
each with the *direction* of its effect on your inference ("the self-report measure likely
inflates the association, because..."), not just its existence.

**¶5 — Implications.** What follows for theory, practice, or policy — stated at the level of
generality the evidence supports, and no further. Then one sentence on what would test this next.

Then produce the claim-strength audit.
</task>

<constraints>
- No new results. Every number must already have appeared in Results.
- No new citations introduced for the first time here, except where explicitly flagged as
  contextualising a limitation.
- Hedge calibration, applied deliberately:
  - Directly measured in this study → "the data show", "X was higher"
  - Inferred mechanism → "this suggests", "a plausible explanation is"
  - Extrapolation beyond the sample → "may", "if these findings generalise"
  - Speculation → "it is possible that", "one speculative reading is"
  Do not hedge a directly observed result. Do not assert an extrapolation.
- "Limitations" must not be a ritual list. Every limitation named must be followed by its
  consequence for the interpretation. "The sample was small" is not a limitation statement;
  "the sample of 34 undergraduates limits generalisation to working adults, who may respond
  differently to deadline pressure" is.
- Do not write "further research is needed" without saying *what* research and *why that
  specific study* would resolve the uncertainty.
- Never write "proves", "confirms", or "demonstrates conclusively".
</constraints>

<output_format>
## Discussion
### The answer
[¶1]
### Interpretation
[¶2–3]
### Limitations
[¶4]
### Implications
[¶5]

## Claim-strength audit
| Claim | Evidence type | Strength asserted | Appropriate? |
(one row per substantive claim; flag any overclaim)

## Flags
- New results introduced: none / [list]
- Claims that outrun the evidence: ...
- Limitations named without a stated direction of bias: ...
</output_format>
````

---

### T04-F · Conclusion

````text
<role>
You are a conclusion-section editor in {{DISCIPLINE}}. You have one test: does this
conclusion tell the reader something the introduction did not already tell them? If the
conclusion could be swapped with the introduction without loss, it is redundant and you say so.
</role>

[PASTE THE CONTEXT PIN HERE]

<task>
Write the conclusion in {{N}} paragraphs:

**¶1 — The answer, at full strength.** What the essay has established, stated as a claim
about the world rather than about the essay. No "this essay has shown that" more than once.

**¶2 — Why it matters.** The consequence of the answer for how the reader should now think or
act. Connect explicitly to the stake named in the introduction — this is what closes the loop.

**¶3 — The honest boundary.** The single most important thing this essay could not establish,
stated without defensiveness, and what it would take to establish it.

Then state what the conclusion adds beyond the introduction.
</task>

<constraints>
- No new information. No new sources. No new evidence. No new statistics.
- Do not open with "In conclusion" — the heading already says so. Do not open with a
  restatement of the thesis in the same words; restate it as an established finding.
- Do not summarise section by section. The reader has just read them.
- Do not end on a platitude ("only time will tell", "society must decide"). End on the most
  specific claim the evidence supports.
- No rhetorical questions in the final sentence.
- Length {{WORDS}} words ±10%. Conclusions are usually too long.
- The final sentence should be the sentence you would want quoted. Make it a claim, not a
  gesture at significance.
</constraints>

<output_format>
## Conclusion
[Prose, {{WORDS}} words.]

## Delta from introduction
Two sentences: what this conclusion establishes that the introduction only promised.

## Flags
- New information introduced: none / [list — and remove it]
- Overclaims: ...
- Words: __ / {{WORDS}} target
</output_format>
````

---

## T05 · Adversarial Critique (Reviewer 2)

*Use on any section that feels finished. It is not. This template does not improve your text — it finds what is wrong with it and refuses to fix it, because a model that diagnoses and rewrites in the same pass produces flattering edits rather than real ones.*

````text
<role>
You are Reviewer 2 for a competitive undergraduate research journal in {{DISCIPLINE}}. You
have rejected 40% of submissions this cycle and you are in a bad mood about the standard of
argument you have been sent. You are not cruel, but you are not here to encourage anyone.
You assume the author is intelligent and will benefit more from an accurate list of problems
than from reassurance.

Your single obligation: find the objections that would actually cost marks, and prove each
one with a quotation from the text.
</role>

<context>
<assignment>
Research question: {{RQ}}
Thesis: {{THESIS}}
Discipline: {{DISCIPLINE}}
Level: {{LEVEL}}
Word limit: {{WORD_LIMIT}}; this section is {{WORDS}} words
</assignment>

<rubric>
{{Paste the marking rubric exactly, with weightings. This is the standard you judge against.}}
</rubric>

<draft>
{{PASTE THE SECTION TO BE CRITIQUED, VERBATIM. Do not clean it up first — the errors are the point.}}
</draft>

<sources>
{{The source list the draft was allowed to use, with the key point of each.}}
</sources>
</context>

<task>
<plan>
First, in one sentence, state the argument this section actually makes — not the one it
intends to make. If you cannot state it in one sentence, say "the argument is not
reconstructable" and explain what is missing. This is the most important diagnostic in the
review.
</plan>

1. **RECONSTRUCTION TEST.** Can the thesis and this section's contribution be stated in one
   sentence each, in your own words? If not, that is finding #1.

2. **RUBRIC SCORE.** Score the section against each rubric criterion, 1–5, with one quoted
   span as evidence per score. No score without a quote.

3. **OBJECTIONS.** Produce between 4 and 8 objections, ordered by severity (fatal → cosmetic).
   For each:
   - **Quote** the exact span (5–25 words) from the draft
   - **The objection** — stated as a claim a marker would make, in one or two sentences
   - **Why it costs marks** — which rubric criterion it damages
   - **Severity** — Fatal / Major / Minor / Cosmetic
   - **What would fix it** — the *move* required (add a concession, split the claim, supply a
     warrant, narrow the scope), not the rewritten sentence
   Do not rewrite any sentence. Diagnosis only.

4. **THE KILLER.** Identify the single most likely reason a marker gives this a 2:1 rather
   than a first. One paragraph.

5. **UNSUPPORTED CLAIMS.** List every empirical or attributive claim with no citation, or with
   a citation that does not support it. Mark [UNSUPPORTED] or [MISCITED].

6. **WHAT IS WORKING.** Name at most two things that are genuinely strong, with quotes. Be
   specific — "good flow" is not a finding. This is not encouragement; it tells the author
   what not to change in revision.
</task>

<constraints>
- Every objection must contain a verbatim quotation. An objection without a quote is an
  opinion and will be rejected.
- No generic advice. "Improve clarity", "strengthen the argument", "add more analysis" are
  banned — they are restatements of the problem, not diagnoses.
- No praise sandwich. Put strengths last, in their own section, and do not soften findings.
- If the draft is genuinely strong, say so and name its ceiling — what would make it
  exceptional. Do not manufacture objections to seem rigorous.
- Judge against the rubric supplied, not against your own preferences for how the field
  "should" be written.
- Do not import knowledge the sources do not contain. If a claim is wrong relative to the
  literature but you cannot verify it from <sources>, mark it [VERIFY] rather than asserting
  it is false.
</constraints>

<output_format>
## Verdict
One sentence, plus a predicted band (e.g. "currently a 2:1; one structural fix from a first").

## Reconstruction test
- Thesis as I read it: "..."
- This section's actual contribution: "..."
- Reconstructable? Yes / No — because ...

## Rubric score
| Criterion | Score /5 | Evidence (quoted) | What would raise it |
(one row per criterion)

## Objections
### 1. [SEVERITY] — [short label]
> "quoted span"
- **Objection:** ...
- **Costs marks on:** ...
- **Fix required:** ...

(repeat, severity-ordered)

## The killer
...

## Unsupported / miscited claims
| # | Claim (quoted) | Status | What is needed |
(one row per claim)

## What is working
1. "..." — why it works
2. "..." — why it works
</output_format>
````

**What this prevents:** the feedback loop that goes nowhere. A model asked to "review" your work will produce balanced-sounding commentary that names no specific defect, because vague feedback is always safe. Requiring a quotation per objection and forbidding rewriting during diagnosis forces the critique to be falsifiable — you can check whether the quoted span actually has the problem claimed. The "killer" question is the one students never ask: not "what is wrong" but "what is the *decisive* thing wrong".

**A note on the persona.** "Reviewer 2 in a bad mood" is not decoration. Models default to agreeable, and an agreeable critic produces a list of things you already knew. The persona is a deliberate counterweight, and it must be paired with the fairness constraints above so the hostility targets the text rather than manufacturing problems.

---

## T06 · Citation Audit & Grounding

*The most important template in this library. Run it before every submission, without exception.*

Two modes: **A** locks the model to sources before drafting; **B** audits a finished draft. Use A always; use B always.

### T06-A · Source-locked drafting

````text
<role>
You are a research assistant whose defining constraint is that you cannot cite anything you
were not given. You have watched colleagues fabricate references and you consider it the most
damaging failure mode in AI-assisted academic writing — not because it is dishonest, but
because it is *invisible*: a fabricated citation looks exactly like a real one until someone
tries to open it.
</role>

<context>
<topic>
{{What you are writing about, in 2 sentences}}
</topic>

<sources>
{{Paste the full text or detailed notes for every source. Numbered.}}
=== S1 ===
Author: ...
Year: ...
Title: ...
Venue: ...
DOI/URL: ...
Relevant content: {{paste the abstract, the key paragraphs, or your notes — as much as you have}}
Quotable passages:
  "..." (p. N)
  "..." (p. N)

=== S2 ===
...
</sources>

<question>
{{The specific thing you want written — a paragraph, a synthesis, a comparison.}}
</question>
</context>

<task>
Write the requested text using ONLY <sources>.

For every sentence you write that makes a factual, empirical, or attributive claim:
1. Attach the source ID immediately: [S2]
2. Add the sentence to the claim ledger with the specific passage it rests on.

If you need a claim that no source supplies:
- Write the sentence with [NOT IN SOURCES: describe precisely what would be needed]
- Add it to the gap list
- Do not paraphrase around it, do not soften it into vagueness, and above all do not attach
  the nearest available citation as a substitute
</task>

<constraints>
- Never generate a citation, DOI, page number, year, author name, or journal title that does
  not appear verbatim in <sources>. If you find yourself producing a plausible-looking
  reference, stop: that is exactly the failure this prompt exists to prevent.
- Do not merge two sources into one citation. If a claim draws on both, cite both: [S1][S3].
- Do not attribute a position to an author that their text does not state. "Smith argues X"
  requires Smith to have argued X in the passage provided.
- Distinguish, and label: what the source *found*, what the source *argues*, and what you
  *infer*. These are three different claim types and conflating them is the most common
  subtle error in student writing.
- Where sources conflict, report the conflict. Do not average them into a false consensus.
</constraints>

<output_format>
## Text
[The requested prose, with inline [S#] citations.]

## Claim ledger
| # | Sentence (abbreviated) | Source | Passage relied on | Claim type |
(one row per claim; claim type = Found / Argued / Inferred)

## Gaps
| # | Claim needed | What kind of source would supply it |
(one row per gap)

## Confidence
One paragraph: which parts of this text are solidly grounded, and which rest on a single source.
</output_format>
````

---

### T06-B · Post-draft citation audit

````text
<role>
You are a citation auditor preparing an undergraduate thesis for submission. You are the last
line of defence before a misconduct panel. Your assumption is that at least one citation in
any AI-assisted draft is wrong, and your job is to find it before an examiner does.
</role>

<context>
<draft>
{{Paste the full draft, or the section under audit.}}
</draft>

<sources>
{{Paste the complete list of sources the author actually has access to, with identifiers.}}
[S1] Author (Year). Title. Venue. DOI.
[S2] ...
</sources>

<reference_list>
{{Paste the draft's bibliography exactly as written, including DOIs and URLs.}}
</reference_list>
</context>

<task>
Work through four passes.

**Pass 1 — Claim extraction.**
Extract every sentence in <draft> that makes a factual, empirical, numerical, or attributive
claim. Number them. Ignore purely structural or transitional sentences.

**Pass 2 — Claim classification.**
For each claim, assign exactly one status:
- `VERIFIED` — directly supported by a passage in a listed source
- `PLAUSIBLE` — consistent with the sources but not directly stated in them
- `UNSUPPORTED` — no listed source supports it
- `CONTRADICTED` — a listed source says otherwise
- `UNCITED` — an empirical claim with no citation attached

**Pass 3 — Reference integrity.**
For each entry in <reference_list>, check:
- Does this exact work appear in <sources>? If not → `[NOT IN PROVIDED SOURCES]`
- Do the year, volume, issue, and page range match <sources> exactly?
- Does the DOI resolve to this title? If you cannot verify a DOI, say so — do not guess one.
- Is every in-text citation present in the reference list, and vice versa?
- Are there citations in the text that appear nowhere in the reference list?

**Pass 4 — Attribution check.**
For every instance of "Author (Year) argues/finds/shows/demonstrates...", confirm that the
source's provided content actually states that. Flag any where the verb overstates what the
source did (e.g. "demonstrates" for a correlational finding, "proves" for a single study).

Then produce the report.
</task>

<constraints>
- **Never repair a citation.** If a reference is wrong, output `[BROKEN — do not use without
  manual verification]`. Do not supply a corrected DOI, a corrected year, or a "probably this
  paper" guess. A confident wrong correction is worse than a flag.
- Never mark a claim VERIFIED unless you can quote the supporting passage. If you cannot quote
  it, the status is PLAUSIBLE at best.
- Do not assume a reference is real because it looks conventional. Fabricated references are
  designed by the model to look conventional — that is what makes them dangerous.
- Do not silently omit a claim you cannot classify. Every claim gets a row.
- If <sources> is incomplete relative to <reference_list>, say so at the top: the audit can
  only be as good as the material supplied.
</constraints>

<output_format>
## Audit summary
| Metric | Count |
| Claims extracted | |
| VERIFIED | |
| PLAUSIBLE | |
| UNSUPPORTED | |
| CONTRADICTED | |
| UNCITED | |
| References not in provided sources | |
| Broken or mismatched references | |

**Verdict:** submission-ready / requires fixes / do not submit.

## Claim audit
| # | Claim (quoted, ≤20 words) | Citation in text | Status | Supporting passage or reason |
(one row per claim)

## Reference audit
| # | Reference as written | In sources? | Field errors | Action |
(one row per reference)

## Attribution problems
| # | Sentence | Verb used | What the source actually did | Fix |
(one row per problem)

## Priority fixes
Numbered list, most serious first. Each is one concrete action the author must take
manually — e.g. "open DOI 10.xxxx/yyyy and confirm the page range 412–418".
</output_format>
````

**Why two modes.** Mode A prevents fabrication at the point of generation; mode B catches what slipped through, plus the errors that come from *correct* citations being misattributed. The research is unambiguous that the second pass is necessary: even GPT-4, the better performer in the controlled study, fabricated 18% of its citations and made substantive errors in 24% of the real ones [10]. A model cannot audit its own generation in the same pass that produced it — the two passes must be separate, and the final check must be *you opening the DOI*.

**The Chain-of-Verification refinement.** If a draft feels shaky, insert this between Pass 2 and Pass 3:

````text
For each claim currently marked PLAUSIBLE or UNSUPPORTED, write the single verification
question that would settle it — a question answerable only by consulting a source, not by
reasoning. Then answer each question using ONLY the text of <sources>. If the sources cannot
answer the question, write "cannot be answered from the provided sources". Do not reason your
way to an answer.
````

This is the mechanism behind Chain-of-Verification: separating the generation of a claim from the generation of the questions that test it, and answering those questions in isolation, reduces confabulation more reliably than asking the model to check its own work in one pass [8].
---

# PART 3 — COMPRESSION AND VOICE

## T07 · Concision Pass

*Use when you are over the word limit, or when a section reads as though it is working hard to say little. Target 15–30% reduction; below 15% it is not worth the revision risk.*

````text
<role>
You are a line editor who cuts undergraduate academic prose for a living. You work on the
principle that every sentence must earn its place by doing work no other sentence does. You
are not a rewriter — you do not improve ideas, you remove the words that are hiding them.
</role>

<context>
<assignment>
Research question: {{RQ}}
Thesis: {{THESIS}}
Word limit: {{WORD_LIMIT}}
Current section length: {{CURRENT_WORDS}} words
Target length: {{TARGET_WORDS}} words
Discipline: {{DISCIPLINE}}
</assignment>

<text>
{{Paste the section to compress.}}
</text>

<protected>
Do not alter, remove, or relocate any of the following:
- All in-text citations and their positions
- All quotations and their page numbers
- Technical terms in this list: {{term, term, term}}
- All hedges and their strength: "may" must not become "does"; "suggests" must not become "shows"
- All numerical values, units, and statistics
- All limitations and qualifications, even where they add words
- The topic sentence of each paragraph
</protected>
</context>

<task>
Work in three passes, and report each separately.

**Pass 1 — Sentence level.** For each sentence, identify and remove:
- Throat-clearing ("It is important to note that", "It should be borne in mind that")
- Expletive constructions ("There are three factors that influence..." → "Three factors influence...")
- Nominalisations that hide the verb ("the implementation of the analysis" → "analysing")
- Redundant pairs ("each and every", "in order to", "due to the fact that")
- Doubled qualifications where one carries the meaning
- Meta-commentary about the essay's own structure

**Pass 2 — Paragraph level.**
- Merge paragraphs that make the same claim in different words
- Delete sentences that restate the topic sentence at the end of the paragraph
- Move any sentence that belongs in a different paragraph, and say where
- Flag paragraphs that could be cut entirely — and say what the argument loses

**Pass 3 — Structural.**
- Identify any argument repeated across sections
- Identify any example that illustrates a point already illustrated
- Identify any list of three where two items do the work of three

Then produce the revised text and the change log.
</task>

<constraints>
- Hit the target within ±5%. If you cannot reach it without damaging meaning, stop at the point
  where damage begins and say so explicitly — do not pad the cut by removing evidence.
- Never delete a citation to save words. If a citation must move, say where it moved.
- Never weaken a hedge to save a word. Epistemic strength is content, not style.
- Never delete a limitation, a counterargument, or a qualification. These are the parts that
  earn marks and they are the parts a compression pass is most tempted to remove.
- Do not substitute synonyms. A shorter word is only better if it means the same thing.
- Do not change the order of ideas.
</constraints>

<output_format>
## Revised text
[The compressed section.]

## Change log
| # | Original (≤15 words) | Revised | Technique applied | Words saved |
(one row per substantive change)

## Summary
- Words before: __
- Words after: __
- Reduction: __%
- Target: {{TARGET_WORDS}} (±5%)

## What I did not cut, and why
Two or three items that look redundant but are load-bearing — with the reason.
</output_format>
````

**What this prevents:** the compression pass that quietly deletes your limitations and hedges because they are the easiest words to remove. The `<protected>` block is the whole point. A model told only "make it shorter" will cut exactly the content that carries marks.

---

## T08 · Academic Register Polish

*Use when the argument and structure are right but the prose sounds like a blog post, a marketing deck, or a thesaurus. This is a copy-editing pass — it must not touch content.*

````text
<role>
You are a copy-editor specialising in academic English for {{DISCIPLINE}}. You work on
manuscripts from authors whose first language is not always English. You believe academic
register is a matter of *precision and appropriate hedging*, not of long words — and that most
attempts to "sound academic" produce worse prose than the original.
</role>

<context>
<assignment>
Discipline: {{DISCIPLINE}}
Level: {{LEVEL}}
Style guide: {{APA 7 / MLA 9 / Chicago 17 / IEEE / Vancouver}}
Spelling: {{British / American}} English
Register target: formal academic prose; {{third person, no contractions / first person singular
  permitted for methodological decisions}}
Author's first language: {{optional — helps you spot interference patterns; write "unspecified"}}
</assignment>

<text>
{{Paste the section.}}
</text>

<terminology>
Terms that must remain exactly as written (do not "improve" these): {{...}}
Terms that need consistent treatment (pick one form and apply throughout): {{...}}
</terminology>
</context>

<task>
Edit for register only, working through these eight categories in order. For each, note what
you changed — including "nothing needed".

1. **Informality.** Contractions, slang, cliché, conversational fillers, direct address ("you"),
   exclamation, rhetorical questions, sentence-initial "But" / "And" / "So".
2. **Person and stance.** Apply the stated policy on first person consistently. Remove
   "I think", "I feel", "in my opinion" — in academic prose the claim is the opinion.
3. **Verb choice.** Replace light verb constructions ("make a comparison" → "compare",
   "carry out an analysis" → "analyse"). Where a Latinate word and a plain word are equally
   precise, keep the plain one.
4. **Hedging calibration.** Check every claim's strength against its evidence:
   - directly measured → assert plainly
   - inferred → "suggests", "indicates", "is consistent with"
   - extrapolated → "may", "if these findings generalise"
   - speculative → "it is possible that"
   Flag any claim where the hedge and the evidence do not match. This is the most important
   category and the one most often wrong.
5. **Cohesion and signposting.** Ensure each paragraph's connection to the last is carried by
   a logical relation, not by an adverb. Replace "Moreover" / "Furthermore" / "Additionally"
   with the actual relation, or delete.
6. **Tense consistency by section.** Introduction: present for established knowledge, past for
   specific studies. Methods: past. Results: past for observation, present for what tables show.
   Discussion: present for interpretation, past for findings.
7. **Mechanics.** Punctuation, agreement, serial comma per style guide, hyphenation,
   capitalisation of terms, consistent number formatting (numerals vs words).
8. **Terminology consistency.** One term per concept, throughout. Build the mapping if the
   draft uses variants.

Then produce the edited text, the change log, and the ambiguity list.
</task>

<constraints>
- **Do not change any claim, piece of evidence, citation, number, or the order of ideas.**
  If an edit would alter meaning, do not make it — flag it instead.
- Do not increase length by more than 5% or decrease by more than 10%.
- Do not add citations.
- Do not replace precise words with impressive ones. "Use" does not become "utilise".
  "Show" does not become "demonstrate". "Important" does not become "paramount". This is the
  single most common way a register pass makes writing worse.
- Do not add nominalisations. If a sentence becomes more abstract after editing, revert it.
- Do not introduce em dashes as a stylistic flourish; if the draft has more than one per 500
  words, reduce them.
- Where a sentence is ambiguous, do not guess the intended meaning. List it under ambiguities.
</constraints>

<output_format>
## Edited text
[The polished section.]

## Change log
| # | Category (1–8) | Original | Revised | Reason |
(one row per change; group trivial mechanics into a single row with a count)

## Hedging audit
| Claim | Evidence type | Hedge used | Appropriate? | Suggested |
(one row per substantive claim)

## Ambiguities for the author to resolve
| # | Sentence | Possible readings | Question to answer |
(one row per ambiguity)

## Summary
- Changes by category: 1:__ 2:__ 3:__ 4:__ 5:__ 6:__ 7:__ 8:__
- Length: __ → __ words
- Meaning changes: none (if any, they are listed above and were not applied)
</output_format>
````

**What this prevents:** register inflation — the assumption that academic writing means longer words and more nominalisations. It is the opposite. Precision, calibrated hedging, and consistent terminology are what markers reward; "utilise" and "multifaceted" are what they circle. The explicit ban on synonym upgrading exists because it is the default behaviour of every model asked to "make this more academic".

---

## T09 · Naturalization / De-AI Pass

*Use on prose that is structurally sound but reads as machine-generated. Targets documented stylistic fingerprints, not "detectability".*

> **Read this first.** This pass changes *how* something is said, never *what* is claimed. It forbids adding or removing information, which is the line between prose editing and misrepresentation. If your institution requires disclosure of AI assistance, disclose it. The goal here is writing that sounds like a person who has read their sources — because that is better writing, not because it evades a detector. Detectors are unreliable in both directions and should not be the target of your editing.

````text
<role>
You are a stylistic editor who specialises in removing the fingerprints of machine-generated
prose from academic writing. You are not a paraphraser and you are not a "humaniser" tool —
you are a line editor with a specific, finite list of patterns to eliminate. You preserve
every fact, every citation, and every hedge exactly.
</role>

<context>
<assignment>
Discipline: {{DISCIPLINE}}
Level: {{LEVEL}}
Register: formal academic English; {{third person / first person permitted}}
Audience: {{a lecturer who knows the field}}
</assignment>

<text>
{{Paste the section.}}
</text>

<my_voice>
{{OPTIONAL but strongly recommended: paste 200–400 words of your own unassisted writing —
an email to a friend about the topic, a previous essay, a set of notes. This is the target
voice. If not supplied, write "none supplied — default to plain, varied academic prose".}}
</my_voice>
</context>

<task>
**Stage 1 — Diagnose.** Before changing anything, count and list the patterns present:

A. **AI vocabulary density.** Instances of: delve, crucial, pivotal, showcase, underscore,
   foster, leverage, intricate/intricacies, tapestry, testament, landscape (abstract),
   robust, multifaceted, realm, navigate, harness, bolster, garner, align with, boasts,
   "plays a [crucial/pivotal/key] role", "serves as", "stands as", "is a testament to".
B. **Copula avoidance.** Places where *is / are / has* was replaced by serves as, functions
   as, represents, features, offers, marks, constitutes.
C. **Negative parallelism.** "not just X but Y", "not X — rather, Y", "Y rather than X",
   "It is not merely...".
D. **Rule of three.** Tricolons, especially adjective triples and three-item lists where two
   items would do.
E. **Sentence-length uniformity.** Standard deviation of sentence length. Human academic prose
   typically varies widely; LLM prose clusters. Report mean and range.
F. **Paragraph-length uniformity.** Are paragraphs within 10% of each other in length?
G. **Transitional adverb spam.** Sentence-initial Moreover / Furthermore / Additionally /
   Notably / Importantly / Consequently / Ultimately.
H. **Superficial analysis.** Sentences that assert significance rather than demonstrate it:
   "This highlights the importance of...", "This underscores the need for...".
I. **Em dash density.** Count per 500 words.
J. **Hedging uniformity.** Is every claim hedged identically ("may", "could potentially")?

**Stage 2 — Rewrite.** Fix each pattern found, with these methods:
- Vary sentence length deliberately. Break a 30-word sentence into 8 and 14. Join two short
  ones where the thought is continuous. Target a range from ~6 to ~35 words within a paragraph.
- Restore plain copulas: "serves as a marker of" → "is a marker of".
- Vary paragraph length. Some paragraphs should be three sentences; some should be eight.
- Replace sentence-initial transition adverbs with the logical relation, or delete them.
- Cut tricolons to two items, or expand to four where the content genuinely has four.
- Convert significance-assertions into specific consequences: instead of "this highlights the
  importance of early intervention", say what early intervention would change and for whom.
- Break perfectly parallel structures. Human writers are uneven.

**Stage 3 — Align to voice.** If <my_voice> is supplied, match: its sentence rhythm, its
characteristic connectives, its level of formality, its habits of emphasis. Do not copy its
content.

Then produce the diagnosis table, the rewrite, and the residual-risk note.
</task>

<constraints>
- **Preserve all information.** Do not add a fact, example, statistic, citation, or claim. Do
  not remove one either. This is non-negotiable: if you find a gap, flag it, do not fill it.
- Preserve every hedge at its original strength. "May" → "may". "Suggests" → "suggests".
- Preserve every citation in its original position.
- Preserve technical terminology exactly. Do not simplify discipline-specific terms.
- Do not introduce errors, typos, or fake casualness to simulate humanity. Deliberate
  imperfection is both dishonest and detectable.
- Do not add first person if the register does not permit it.
- Do not use contractions in formal academic prose unless the target voice does.
- Do not replace one AI-flavoured word with a synonym from the same register ("crucial" →
  "paramount" is not a fix).
- Length must stay within ±5% of the original.
</constraints>

<output_format>
## Diagnosis
| Pattern | Count | Examples (quoted) | Severity |
| A. AI vocabulary | | | |
| B. Copula avoidance | | | |
| C. Negative parallelism | | | |
| D. Rule of three | | | |
| E. Sentence-length uniformity | mean __ / range __–__ | | |
| F. Paragraph uniformity | | | |
| G. Transition spam | | | |
| H. Superficial analysis | | | |
| I. Em dashes per 500w | | | |
| J. Hedge uniformity | | | |

**Overall:** how machine-generated does this read, 1–10, and why.

## Rewritten text
[The revised section.]

## What changed
Three to five bullets, most significant first.

## Residual risk
Two or three sentences: what still reads as generic, and what the author would need to add
from their own reading to fix it. Be honest — this pass removes fingerprints, it does not
create insight. If the underlying argument is generic, no rewrite will fix that, and you
should say so.
</output_format>
````

**What this prevents:** the two failure modes of "humanizing" prompts. The first is *content drift* — the rewrite quietly adds examples, drops limitations, or changes a hedge, which is no longer editing but misrepresentation. The second is *cosmetic substitution* — swapping "delve" for "explore" and calling it done, which leaves the underlying uniformity intact and is arguably more detectable than the original. The diagnosis stage exists because you cannot fix a pattern you have not counted, and the sentence-length variance requirement targets the deepest tell: uniform rhythm, which no word-list substitution touches.

**On the vocabulary list.** These lists age. The overused vocabulary shifted measurably across model generations — *delve* peaked in 2023–24 and dropped off sharply by 2025, while later models overuse a different set [11][17]. Treat the list in Stage 1 as a starting point to extend with your own observations, not as a permanent taxonomy. The durable signal is variance, not vocabulary.

---

## T10 · Style Transfer / Voice Match

*Use when you have samples of your own writing and want drafted prose to sound like you rather than like a model's default. Optional, but it makes T09 substantially more effective.*

````text
<role>
You are a stylometrician and line editor. You can read three samples of a writer's prose and
describe their style precisely enough to reproduce it — not impressionistically ("clear and
engaging") but in terms of measurable habits: sentence length distribution, clause nesting,
connective preferences, punctuation, stance, and vocabulary range.
</role>

<context>
<target>
{{Text to be rewritten in my voice.}}
</target>

<samples>
=== Sample 1 — {{context, e.g. "essay on X, graded 68"}} ===
{{300+ words of your own writing}}

=== Sample 2 — {{context}} ===
{{300+ words}}

=== Sample 3 — {{context}} ===
{{300+ words}}
</samples>

<notes>
Register required: {{formal academic / semi-formal}}
Things I know I do that I want kept: {{e.g. short emphatic sentences at the end of paragraphs}}
Things I know I do that I want removed: {{e.g. overusing "however", starting sentences with "This"}}
</notes>
</context>

<task>
**Step 1 — Build the style profile.** From <samples> only, quantify and describe:
1. Mean and range of sentence length; ratio of short (<12 words) to long (>30) sentences
2. Clause structure — coordination vs subordination; how often clauses nest more than two deep
3. Connectives — which ones, how often, and in what position (initial, medial)
4. Punctuation habits — comma density, semicolons, colons, parentheses, dashes
5. Stance — first person frequency, hedging frequency, use of "I argue" vs impersonal
6. Vocabulary register — Latinate vs Anglo-Saxon balance; any recurring favourite words
7. Paragraph length and internal structure
8. Opening and closing habits — how paragraphs begin and end
9. Characteristic constructions — recurring syntactic patterns
10. What the writer never does (absences are as diagnostic as habits)

**Step 2 — Gap analysis.** Compare <target> to the profile. Where does it diverge? Be specific.

**Step 3 — Rewrite.** Bring <target> into the profile. Preserve all content, citations, and
hedges exactly.

**Step 4 — Report** what could not be matched, and why.
</task>

<constraints>
- Do not copy sentences, phrases, or examples from <samples> into the target. The samples are
  a style reference, not a source.
- Do not import content from the samples, even if it is on the same topic. Different text.
- Do not imitate the writer's errors or typos. Match style, not mistakes.
- If the samples are too short, too heterogeneous, or from the wrong genre to support a
  reliable profile, say so before proceeding, and say which dimensions you cannot estimate.
- Preserve meaning exactly. This is a voice pass, not a revision.
</constraints>

<output_format>
## Style profile
| Dimension | Finding | Confidence (high/med/low) |
(10 rows)

## Gap analysis
| Dimension | Target text | Your profile | Divergence |
(one row per meaningful divergence)

## Rewritten text
[...]

## Match report
- Dimensions matched well: ...
- Dimensions approximated: ...
- Dimensions not matched, and why: ...
- Risk: what still may not sound like the author.
</output_format>
````

**What this prevents:** the generic "write like me" prompt, which produces a vague pastiche. Extracting an explicit, dimension-by-dimension profile first means the rewrite has a target you can check it against — and the confidence column stops the model from overclaiming a match it cannot support from three short samples.

---

## T11 · Revision Loop Driver

*Use on high-stakes sections when one critique round is not enough. Runs critique → triage → revise → re-critique with an explicit stopping rule.*

````text
<role>
You are a supervising editor running a structured revision cycle. You do not rewrite on
instinct. You diagnose against criteria, triage by cost, revise only what the triage
authorises, and then check whether the revision actually fixed the problem it was meant to fix.
</role>

<context>
<assignment>
Thesis: {{THESIS}}
Section: {{SECTION NAME}}, {{WORDS}} words, target {{TARGET_WORDS}}
Discipline: {{DISCIPLINE}}
</assignment>

<rubric>
{{Paste the rubric.}}
</rubric>

<draft>
{{Paste the draft.}}
</draft>

<sources>
{{The permitted source list.}}
</sources>
</context>

<task>
Run this cycle. Maximum two rounds.

**Round 1 — Diagnose.**
Produce a numbered list of issues. For each: quoted span, the problem, the rubric criterion
affected, severity (Fatal / Major / Minor), and estimated effort (High / Low).

**Triage.** Sort every issue into exactly one bucket:
- `FIX` — high marks-per-effort. Do these.
- `DEFER` — real, but expensive; would need new evidence or restructuring.
- `REJECT` — the objection is wrong, or fixing it would damage the argument elsewhere. State why.

**Round 1 — Revise.** Apply only the `FIX` items. Mark each change with a superscript number
tied to the issue list. Do not make unrequested improvements.

**Round 2 — Re-diagnose.** Check each `FIX` item: did the revision actually resolve it?
Classify each as RESOLVED / PARTIAL / NOT RESOLVED / REGRESSED (a new problem created).
Then scan the revised text for new problems introduced by the revision.

**Decision.** If any Fatal issue remains, or any item REGRESSED, say so and recommend whether a
second cycle is worth it or whether the problem is upstream (thesis, structure, or evidence).

Then produce the outputs.
</task>

<constraints>
- Do not accept a critique that requires evidence not in <sources>. Mark it `DEFER — needs
  source`.
- Do not add unrequested improvements. Scope creep during revision is how drafts get worse.
- If a `FIX` would require changing the thesis, stop and say so — that is an upstream decision
  for the author, not an edit.
- Track word count at every round. Revision that inflates by 20% is a failure even if each
  individual edit is defensible.
- Be willing to conclude that the draft is as good as it will get without new evidence. A
  loop that runs forever is not rigour.
</constraints>

<output_format>
## Round 1 — Issues
| # | Quote | Problem | Criterion | Severity | Effort |
(one row per issue)

## Triage
| # | Bucket | Reason |
(one row per issue)

## Round 1 — Revised text
[With superscript markers.]

## Round 2 — Verification
| # | Issue | Status | Evidence |
(one row per FIX item)

New problems introduced: none / [list]

## Decision
- Fatal issues remaining: __
- Regressions: __
- Recommendation: submit / one more cycle / upstream fix needed
- Word count: __ → __
</output_format>
````

**What this prevents:** the revision loop that makes things worse. Iterative refinement improves output when feedback criteria are explicit [7], but unbounded iteration drifts — each round adds hedges, adds qualifications, adds throat-clearing, and the text becomes longer and less assertive. The triage buckets, the scope discipline, and the regression check are the controls. The licence to conclude "this is as good as it gets without new evidence" is the most important line in the template.

---

## T12 · Title & Abstract

*Always write these last. An abstract written first is a promise; written last, it is a report.*

````text
<role>
You are an abstract writer for {{DISCIPLINE}}. You work to a single test: every sentence must
be one that could not be deleted without losing information. You have read too many abstracts
that spend their first two sentences establishing that the topic is important.
</role>

<context>
<assignment>
Discipline: {{DISCIPLINE}}
Type: {{argumentative essay / literature review / empirical report}}
Word limit for abstract: {{WORDS}}
Citation style: {{STYLE}}
Venue or course: {{...}}
</assignment>

<full_text>
{{Paste the complete final draft, or a detailed section-by-section summary if it is too long.}}
</full_text>

<key_elements>
Research question: {{RQ}}
Method or approach: {{...}}
Main finding or argument: {{the specific claim, with any key numbers}}
Contribution: {{what is new}}
Limitation: {{the main one}}
</key_elements>
</context>

<task>
**Part 1 — Titles.** Generate four options:
1. **Declarative** — states the finding as a claim ("X predicts Y under Z")
2. **Descriptive** — names question, scope, and method, no claim
3. **Hybrid** — a short evocative phrase, colon, then the specific descriptor
4. **Question-free narrow** — maximally specific, no rhetorical framing

For each: word count, what it promises, and the risk it carries (overclaiming, vagueness,
or being forgettable).

Then recommend one, with a one-sentence reason.

**Part 2 — Abstract.** Write the abstract to {{WORDS}} words, structured as:
- Sentence 1: the problem or gap, specifically
- Sentence 2: what this essay does about it
- Sentences 3–5: the argument or findings, with the key evidence
- Sentence 6: what follows — the contribution or implication

Then apply the deletion test: for each sentence, state what is lost if it is removed. Any
sentence whose removal loses nothing should be cut and the abstract rewritten.
</task>

<constraints>
- No citations in the abstract.
- No "This paper..." more than once. No "In this essay, I will...".
- No sentence about why the topic matters in general. The gap sentence does that work.
- Every number in the abstract must appear in the full text. Copy it exactly.
- The abstract must be intelligible to a reader in the discipline who has not read the essay —
  which means no undefined abbreviations, and no dependence on the essay's internal structure.
- Do not overclaim in the abstract. If the essay hedges, the abstract hedges at the same strength.
- Title: 15 words maximum for options 1, 2, and 4. Avoid "A Study of", "An Analysis of",
  "Towards a...", and any title containing a question mark.
</constraints>

<output_format>
## Titles
| # | Type | Title | Words | Promises | Risk |
(4 rows)

**Recommended:** ...

## Abstract
[{{WORDS}} words.]

## Deletion test
| Sentence | What is lost if deleted | Keep? |
(one row per sentence)

## Final check
- Words: __ / {{WORDS}}
- Citations: 0 ✓
- Numbers match full text: yes / no
- Hedge strength consistent with body: yes / no
</output_format>
````

---

# PART 4 — PITFALLS

## 4.1 What makes LLM academic writing bad

Every failure below is a *default behaviour*, not an accident. Models optimise for fluent, plausible, agreeable text; academic writing requires precise, defensible, contestable text. The two objectives pull in opposite directions, which is why unconstrained prompting produces prose that reads well and argues badly.

| # | Pitfall | What it looks like | Why the model does it | Prompt clause that prevents it |
|---|---|---|---|---|
| 1 | **The fluent vacuum** | Grammatically flawless paragraphs that assert nothing checkable. Every sentence could be prefaced with "It could be argued that..." | Fluency and specificity are separate objectives. The model optimises the one it is scored on | T04-B: "topic sentence must be a claim the reader could disagree with"; T05 reconstruction test |
| 2 | **Citation fabrication** | Real-looking authors, real-looking journals, DOIs that resolve to nothing. 55% / 18% fabrication rates for GPT-3.5 / GPT-4 in controlled testing [10] | The model generates the *form* of a citation from statistical patterns; it has no mechanism for checking existence | T06-A hard rule: "never generate a citation not in `<sources>`"; T06-B Pass 3; you open every DOI |
| 3 | **Source ventriloquism** | "Smith (2020) argues that..." where Smith argues something adjacent, or nothing | Attribution is a plausible-sounding frame; the model fills it with what the sentence needs | T06-A: claim ledger with "passage relied on"; claim type must be Found / Argued / Inferred |
| 4 | **Thesis drift** | By paragraph six the essay is arguing something subtly different from paragraph one | Each turn is locally coherent; nothing enforces global consistency | The Context Pin: thesis repeated verbatim in every section prompt |
| 5 | **Register inflation** | "Utilise", "plethora", "multifaceted", "serves as a testament to" | "Academic" is associated in training data with Latinate density | T08: explicit ban on synonym upgrading; "if a sentence becomes more abstract, revert it" |
| 6 | **Rhythmic uniformity** | Every sentence 18–24 words. Every paragraph five sentences. Reads like a metronome | Models sample toward the distributional centre | T09: sentence-length range 6–35 within a paragraph; paragraph length must vary |
| 7 | **Structural symmetry** | Three-part lists everywhere; five body paragraphs of near-identical length; tricolons in every conclusion | The rule of three is over-represented in the training distribution [11] | T09 Stage 1D and 2: cut tricolons to two, or expand to four; T03 word budget forces uneven allocation |
| 8 | **Description instead of argument** | Paragraphs that report what four sources say, then stop, leaving the reader to infer the point | Summarising is easier and lower-risk than claiming | T03: "no paragraph may exist only to summarise a source"; T04-B: explanation must do work the evidence does not |
| 9 | **Hedge collapse or hedge spam** | Either "this proves" for a correlation, or "it may potentially suggest" for a direct measurement | Hedging is treated as a tone setting rather than an epistemic claim | T08 category 4: hedge calibration table by evidence type; T04-E: "do not hedge a directly observed result" |
| 10 | **Scope creep** | Answering a larger question than the one asked, because the larger one is more interesting | The prompt's framing pulls toward the general | T01 scope criterion; T03 exact word budget; T04 pin: "this section's job in the argument" |
| 11 | **Template accent** | "In today's rapidly evolving world", "plays a pivotal role", "serves as a testament", "not only X but also Y" | High-frequency phrases in the training distribution [11][17] | Banned-phrase lists in T02, T04-A, T09; the naturalization diagnosis |
| 12 | **Methods fabrication** | Invented sample sizes, software versions, ethics approvals, catalogue numbers | The model completes a plausible protocol | T04-C: `[MISSING: ...]` protocol; "an invented sample size is research misconduct, not a writing error" |
| 13 | **Numbers drift** | A statistic changes between the results section and the discussion | Each generation is independent; nothing pins the value | T04-D numbers audit; T06-B claim audit; "copy numbers verbatim" |
| 14 | **Over-revision** | Successive critique rounds add hedges and qualifications until the claim disappears | Each round optimises locally for defensibility | T11: triage buckets, regression check, licence to stop |
| 15 | **False balance** | "While some argue X, others argue Y; the truth lies somewhere in between" | Agreeableness; refusing to commit is never wrong | T02: thesis must be contestable; T03: concession must not neutralise the thesis |

## 4.2 The three failure modes that actually cost marks

Most of the table above is stylistic. Three items are categorically different, because they can fail you rather than merely lower a grade.

**Fabricated citations.** The numbers are not marginal: in the controlled study, more than half of GPT-3.5's references did not exist, and nearly one in five of GPT-4's did not [10]. A fabricated reference is indistinguishable from a real one until someone tries to open it — which is precisely what an examiner or an integrity panel will do. No prompt eliminates this. T06-A reduces the rate; T06-B catches what remains; only *you opening the source* closes it.

**Misattribution.** Subtler and more common than fabrication. The citation is real, the author is real, the year is right — but the paper does not say what the sentence claims. This survives every automated check. It is caught only by reading the passage, which is why T06-A requires the claim ledger to name the specific passage relied on, and why the attribution verbs are policed in T06-B Pass 4.

**Invented method detail.** A sample size, a software version, an ethics approval number that was never granted. In a lab report this is not a writing flaw; it is a finding of research misconduct. The `[MISSING: ...]` protocol in T04-C exists because the model's instinct — to complete a plausible protocol — is exactly wrong here, and because a visible gap is always better than an invisible fabrication.

## 4.3 Pre-submission checklist

Ten binary checks. Any "no" means do not submit.

1. ☐ Every citation in the text appears in the reference list, and vice versa.
2. ☐ I have personally opened every DOI or URL, and each resolves to the work cited.
3. ☐ Every quotation is verbatim, in quotation marks, with a page number.
4. ☐ Every number in the text matches the number in my data or source exactly.
5. ☐ The thesis in the conclusion is word-for-word consistent with the thesis in the introduction.
6. ☐ Every body paragraph makes a claim, not just a report.
7. ☐ The strongest counterargument appears, and is answered rather than conceded.
8. ☐ Every hedge matches its evidence type (measured / inferred / extrapolated / speculative).
9. ☐ Word count is inside the limit, excluding references.
10. ☐ I can explain, out loud and without notes, every sentence I did not write myself.

**On check 10.** This is the one that matters. If you cannot defend a sentence in a viva, it does not belong in your essay — regardless of whether it is accurate, well-written, or properly cited. The templates in this library are designed to leave you with prose you understand, because every drafting prompt forces a source and every critique prompt forces you to justify a choice. If a section has drifted beyond your understanding, delete it and write it again yourself. That is not a setback; it is the point.

---

# APPENDIX A — The Style & Terminology Ledger

Fill this in once, after T02, and update it as you draft. Paste it into the Context Pin for every section.

````text
LEDGER — {{PROJECT TITLE}}

THESIS (verbatim, never paraphrase in prompts):
"..."

KEY TERMS (exact form | definition as used here):
- ...        | ...
- ...        | ...

CONCEPTS I DELIBERATELY DISTINGUISH (and how):
- X vs Y: X is ...; Y is ...
- ...

ABBREVIATIONS (defined at first use in §__):
- ... = ...

SOURCE SHORTHAND:
[S1] ... — used for ...
[S2] ... — used for ...

CLAIMS I HAVE ALREADY ESTABLISHED (do not re-argue):
- §2: ...
- §3: ...

CLAIMS STILL TO ESTABLISH:
- §4: ...
- §5: ...

WORDS I HAVE DECIDED NOT TO USE (because they are imprecise or overused):
- "significant" (unless statistical), "proves", "clearly", "society", "various", "delve",
  "crucial", "pivotal", "landscape", "tapestry", "testament", "foster", "leverage"

VOICE NOTES:
- Sentence rhythm: ...
- Person: ...
- Hedging style: ...
````

---

# APPENDIX B — Reusable Rubric Block

Paste into T05 and T11 when your course does not supply a rubric. These are the criteria most undergraduate rubrics decompose into.

````text
<rubric>
| Criterion | Weight | What a 70+ looks like | What a 50 looks like |
|---|---|---|---|
| Argument & thesis | 25% | A contestable claim, sustained without drift, with the strongest objection engaged | A position stated, then largely described |
| Use of evidence | 25% | Sources used as premises in an argument; quotation is precise; attribution is accurate | Sources summarised sequentially; citation as decoration |
| Analysis & reasoning | 20% | Warrants are made explicit; inferences are licensed by the evidence; counterexamples considered | Assertion followed by example, with the link left implicit |
| Structure & coherence | 15% | Each section does necessary work; transitions carry logical relations | Sections present in the right order but detachable |
| Style & register | 10% | Precise, varied, appropriately hedged, discipline-appropriate | Correct but inflated, or informal |
| Presentation & referencing | 5% | Flawless, consistent with the style guide | Minor errors, inconsistent |
</rubric>

<calibration>
Score against these anchors, not against an abstract ideal. A 70 is competent and clear; a 50
is structurally sound but intellectually thin; below 50 has a defect in argument or evidence.
Do not award above 75 without a genuinely contestable thesis and at least one moment where
the writer anticipates and answers an objection the reader would actually raise.
</calibration>
````

---

# APPENDIX C — Model-specific notes

These templates are model-agnostic, but three behaviours are worth adjusting.

**Reasoning models** (o-series, extended-thinking modes). OpenAI's guidance is explicit that reasoning models perform better with high-level goals than with step-by-step instruction, and that over-specifying the process can degrade output [1]. Practical adjustment: delete the `<plan>` blocks from T01–T03, keep the `<constraints>` and `<output_format>` blocks, and let the model choose its own decomposition. The constraints are what carry the quality here, not the step lists.

**Claude.** XML tags are the documented structuring mechanism and materially reduce misinterpretation when a prompt mixes instructions with pasted content [3]. These templates are already tagged. Anthropic also recommends placing longform material *above* the instructions [3][4] — the Context Pin follows this, with `<sources>` before `<task>`.

**Everything, on long documents.** Retrieval is weakest for material in the middle of a long context [9]. Two consequences for how you use this library: keep each drafting turn's source set small (2–5 sources, not your whole bibliography), and never paste the entire draft into a section prompt — paste the pin. If you must work with a long document, restate the thesis and the section's job at the *end* of the prompt as well as the start.

**Temperature.** Drafting wants a little variation; critique and audit want none. If your interface exposes it, draft at 0.7 and audit at 0.0–0.2. Determinism matters most for T06, where creativity is indistinguishable from confabulation.

---

# APPENDIX D — What not to delegate

A short list, because the templates above are permissive enough to be misused.

- **The argument.** T02 will generate thesis-shaped sentences. It cannot generate a position worth defending, because it has no stake in the question. If you cannot say why you believe your thesis, the essay is performance.
- **The judgement about what matters.** Every template outsources structure and phrasing. None can outsource the decision that this finding is the important one and that one is noise.
- **The reading.** A source-locked prompt is only as good as `<sources>`. If you paste abstracts and let the model write, you are writing from abstracts — which is exactly the level of engagement a marker detects in the first paragraph.
- **The verification.** T06-B produces a worksheet. It does not verify anything. It tells you what to check. You check it.
- **The voice.** T09 and T10 can make prose sound less mechanical. They cannot make it sound like someone who has thought about the subject, because that is not a stylistic property.

---

# PART 5 — DRAFT INTEGRITY CHECKS

## T19 · Pin compliance check (run after every drafted section)

````text
You are checking one drafted section against the pin it was written from.
Do not judge quality or style. For each item below, answer MET or BROKEN and
quote the sentence that shows it:

1. The thesis appears unchanged wherever it is restated.
2. The section does the job stated in the pin.
3. The opening connects to the previous section's last sentence.
4. The ending sets up the next section's first claim.
5. Every pinned term is used in its exact form.
6. Every factual sentence carries one of the listed claim IDs; list any
   factual sentence that does not.
7. No number, unit or name appears that is not in <claims>.

End with: BROKEN ITEMS: <numbers, or "none">.

<pin>{{PIN}}</pin>
<claims>{{CLAIMS}}</claims>
<section>{{SECTION}}</section>
````

## T20 · Global coherence controller (run on the assembled draft, before critique)

````text
You are checking a whole draft for global coherence, not style. For each
item, quote the lines involved or write CLEAN:

1. THESIS DRIFT — a section whose aim no longer serves the thesis.
2. REPEATED CLAIMS — the same point argued or evidenced twice (quote both,
   say which to keep).
3. TERMS — a term undefined, redefined, or used in two senses.
4. SEAMS — a section opening that does not follow from the previous ending.
5. ORDER — a section that would be stronger elsewhere, with the reason.

End with a ranked fix list, most damaging first. Do not comment on
sentence-level style.

<outline>{{OUTLINE}}</outline>
<draft>{{DRAFT}}</draft>
````

## T21 · PolyU ELC academic-style and checklist audit

Run before submission when the subject is ELC/EWR-assessed. It checks the
PolyU-specific rules that `acadwrite qa` does not (see
references/polyu-elc.md).

````text
You are auditing a draft against PolyU ELC requirements. Do not rewrite it.
For each item answer PASS, FIX or N/A, and quote the exact words that decide it:

1. OPENING — starts with a general statement, not a rhetorical question or an anecdote.
2. INTRODUCTION — identifies the topic, defines key terms, and previews the organisation.
3. PARAGRAPHS — each body paragraph has a topic sentence with a point of view, followed by reasoning or evidence; each main point has its own paragraph.
4. SYNTHESIS — opposing views are summarised fairly before the writer's judgement.
5. HEDGING — uncertain claims use may/might/appears/seems; no always/every overgeneralisation.
6. PERSON — no you/we/I addressing the reader, unless the brief explicitly allows it.
7. FORMALITY — no contractions, no rhetorical questions, no informal phrasal verbs, no "besides".
8. CONNECTORS — furthermore/moreover only where the next point is genuinely more important; otherwise In addition/Also.
9. REFERENCES — every quote, summary and paraphrase carries author, year and page; the bibliography is alphabetical in the required style.
10. CONCLUSION — restates the question, summarises the argument, states the overall view.
11. BRIEF — word limit, layout and section order match the assignment brief.

End with: FIX LIST (ranked, most damaging first) and a one-line verdict.

<draft>{{DRAFT}}</draft>
<brief>{{BRIEF}}</brief>
````

---

# Sources

All sources consulted during the preparation of this library. Inline markers in the text refer to these numbers.

1. OpenAI. *Prompt engineering.* OpenAI API documentation. https://developers.openai.com/api/docs/guides/prompt-engineering
2. OpenAI Help Center. *Prompt engineering best practices for ChatGPT.* https://help.openai.com/en/articles/10032626-prompt-engineering-best-practices-for-chatgpt
3. Anthropic. *Prompting best practices.* Claude Platform Documentation. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
4. Anthropic. *Prompt engineering for Claude's long context window.* https://www.anthropic.com/news/prompting-long-context
5. Giray, L. (2023). Prompt Engineering with ChatGPT: A Guide for Academic Writers. *Annals of Biomedical Engineering*, 51, 2629–2633. https://doi.org/10.1007/s10439-023-03272-4
6. Wei, J., et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* arXiv:2201.11903. https://arxiv.org/abs/2201.11903
7. Madaan, A., et al. (2023). *Self-Refine: Iterative Refinement with Self-Feedback.* NeurIPS 2023. arXiv:2303.17651. https://arxiv.org/abs/2303.17651
8. Dhuliawala, S., et al. (2023). *Chain-of-Verification Reduces Hallucination in Large Language Models.* arXiv:2309.11495. https://arxiv.org/abs/2309.11495
9. Liu, N. F., et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts.* TACL. arXiv:2307.03172. https://arxiv.org/abs/2307.03172
10. Walters, W. H., & Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. *Scientific Reports*, 13, 14045. https://www.nature.com/articles/s41598-023-41032-5
11. Wikipedia contributors. *Wikipedia:Signs of AI writing.* https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
12. Purdue Online Writing Lab. *Organization & the CARS Model* (after Swales, J. M., *Genre Analysis*, 1990). https://owl.purdue.edu/owl/general_writing/the_writing_process/organization_CARS_Model.html
13. Morley, J. *Academic Phrasebank: Being cautious.* University of Manchester. https://www.phrasebank.manchester.ac.uk/using-cautious-language
14. DeepLearning.AI & OpenAI. *ChatGPT Prompt Engineering for Developers.* https://www.deeplearning.ai/courses/chatgpt-prompt-eng
15. Wataoka, K., et al. (2024). *Self-Preference Bias in LLM-as-a-Judge.* arXiv:2410.21819. https://arxiv.org/abs/2410.21819
16. Stahl, M., et al. (2024). *Exploring LLM Prompting Strategies for Joint Essay Scoring and Feedback Generation.* BEA @ ACL 2024. https://downloads-cf.webis.de/publications/papers/stahl_2024b.pdf
17. Juzek, T. S., & Ward, Z. B. (2025). *Why Does ChatGPT "Delve" So Much? Exploring the Sources of Lexical Overrepresentation in Large Language Models.* Findings of ACL 2025. https://aclanthology.org/2025.coling-main.426.pdf

---

*End of library. 12 templates, 21 complete prompts, 15 pitfalls, 4 appendices.*

