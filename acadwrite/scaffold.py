"""Project scaffolding for essays / reports / lab write-ups."""
import os

SECTION_FILES = {
    "essay": ["01-introduction.md", "02-body.md", "03-conclusion.md"],
    "report": ["01-introduction.md", "02-background.md", "03-methodology.md",
               "04-results.md", "05-discussion.md", "06-conclusion.md"],
    "lab": ["01-aim.md", "02-method.md", "03-results.md", "04-discussion.md",
            "05-conclusion.md"],
}

SECTION_HINTS = {
    "01-introduction.md": ("Function: orient the reader, establish what is at stake, state the "
                           "thesis/aim. CARS moves: territory -> niche/gap -> occupy (thesis). "
                           "No dramatic hooks, no dictionary definitions."),
    "01-aim.md": ("Function: state the aim/hypothesis. Exactly one independent variable and one "
                  "dependent variable, disprovable."),
    "02-body.md": ("Function: one claim per paragraph - claim, evidence, warrant. Topic sentence "
                   "carries the claim; evidence is quoted/paraphrased with citation; the warrant "
                   "explains why it supports the claim."),
    "02-background.md": ("Function: prior work and concepts the rest depends on. Present tense for "
                         "established knowledge; signal the gap this work fills."),
    "02-method.md": ("Function: procedure in past simple, enough detail to replicate. "
                     "Input -> action -> why -> output, one sentence per output. No imperative "
                     "commands copied from a protocol."),
    "03-results.md": ("Function: transformed data only - figures, tables, measured values. "
                      "No interpretation. 'Table 1 shows...' (present) + findings (past)."),
    "03-methodology.md": "Function: design, data, methods, limitations of method (past tense).",
    "03-conclusion.md": ("Function: restate thesis (not verbatim), summarize warrants, answer "
                         "'so what', no new evidence, no generic positivity."),
    "04-results.md": ("Function: transformed data only. One table/graph per result, every number "
                      "with a unit."),
    "04-discussion.md": ("Function: interpret - compare to expectation, explain mechanism, name "
                         "one limitation with its cause. Hedge causal claims (shows > suggests > "
                         "may). Never restate the method."),
    "05-discussion.md": ("Function: interpret results against prior work; explain disagreements; "
                         "state limitations honestly; hedge causal claims."),
    "05-conclusion.md": "Function: answer the aim with a number, state the concrete next step.",
    "06-conclusion.md": ("Function: summarize findings, answer the research question, note scope "
                         "and implications, no new material."),
}

BRIEF_TMPL = """# Brief — {title}

- Document type: {dtype}
- Citation style: {cite}
- Word limit: (fill in)
- Deadline: (fill in)
- Assignment prompt / rubric: (paste here)

## Success criteria (top-band rubric markers)
1. Contestable thesis/aim sustained throughout.
2. Evidence used to DEVELOP the argument, not merely illustrate it.
3. Synthesis across sources; explicit warrants.
4. Counterarguments addressed and answered.
5. Conclusion that answers the aim with specifics.
6. <=1 mechanical error per page; citations smoothly integrated.
"""

RESEARCH_TMPL = """# Research notes

Source grid — one block per source. Every fact the draft uses must trace here.

## S1 Author (Year)
- Full citation: (IEEE/APA/Harvard per project style)
- Type / where found:
- Key claims:
- Quotes (with page/§): "the exact words from the S1 block" (p. 1)
- Relevance to which section:
- My notes:
"""

OUTLINE_TMPL = """# Outline

## Thesis / aim (one sentence)

## Argument map
| Section | Claim | Evidence (source) | Warrant |
|---|---|---|---|
| | | | |

## Counterarguments to address
-

## Terminology ledger (discipline terms + agreed wording)
-
"""

PROJECT_YAML = """# acadwrite project config
title: {title}
type: {dtype}
citation: {cite}
word_limit: null
deadline: null
"""

REFERENCES_TMPL = "# References\n\n(Collect here; renumber for IEEE at the end)\n"

CLAIMS_TMPL = """{
 "sources": [
  {"id": "S1", "citation": "Author, A. (Year). Title. Journal, vol(issue), pages.", "doi": ""}
 ],
 "claims": [
  {"id": "C1", "text": "One factual claim the draft will make.", "source_ids": ["S1"],
   "quote": "the exact words from the S1 block"}
 ]
}
"""


def create(title, dtype="essay", cite="ieee", outdir=None):
    slug = "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")[:60] or "project"
    base = outdir or os.path.join(os.getcwd(), slug)
    os.makedirs(os.path.join(base, "draft"), exist_ok=True)
    files = {
        "00-brief.md": BRIEF_TMPL.format(title=title, dtype=dtype, cite=cite),
        "01-research-notes.md": RESEARCH_TMPL,
        "02-outline.md": OUTLINE_TMPL,
        "project.yaml": PROJECT_YAML.format(title=title, dtype=dtype, cite=cite),
        "references.md": REFERENCES_TMPL,
        "claims.json": CLAIMS_TMPL,
    }
    for name in SECTION_FILES[dtype]:
        files[os.path.join("draft", name)] = "# %s\n\n%s\n\n" % (
            name.replace(".md", "").replace("-", " ").title(), SECTION_HINTS.get(name, ""))
    for rel, content in files.items():
        path = os.path.join(base, rel)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    return base, list(files)
