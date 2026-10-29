"""Revision guard: protected spans survive, and the revision does not degrade.

Run after every revise/humanize pass:  acadwrite guard BEFORE AFTER
  1. Protected spans (numbers with units, percentages, years, citations,
     DOIs, URLs, CVE/RFC ids, acronyms, inline code) must appear in AFTER at
     least as often as in BEFORE.
  2. Drift: the measured humanizer signature (padding + lower diversity,
     longer and more uniform sentences) fails the pass.
Exit codes: 0 clean, 2 violation.
"""
import re
from collections import Counter

from . import metrics as M

SPAN_PATTERNS = [
    ("code", re.compile(r"`[^`\n]+`")),
    ("url", re.compile(r"https?://[^\s)>\]]+")),
    ("doi", re.compile(r"\b10\.\d{4,9}/[^\s,;)\]]+")),
    ("cve", re.compile(r"\bCVE-\d{4}-\d{4,}\b")),
    ("rfc", re.compile(r"\bRFC\s?\d{3,5}\b")),
    ("citation", re.compile(r"\[\d+(?:\s*[-,\u2013]\s*\d+)*\]|\([A-Z][A-Za-z'\-]+(?: et al\.)?,? \d{4}[a-z]?\)")),
    ("number", re.compile(r"(?<![\w.])\d+(?:[.,]\d+)*(?:\s?(?:%|[A-Za-z]{1,6}(?:/[A-Za-z]{1,4})?))?(?!\w)(?!\.\d)")),
    ("acronym", re.compile(r"\b[A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)*\b")),
]
UNITLESS_NUMBER = re.compile(r"^\d+(?:[.,]\d+)*$")

THRESHOLDS = {
    "word_growth_pct": 10.0,     # padding: words grew by more than this ...
    "ttr_drop": 0.02,            # ... while TTR fell by more than this
    "mtld_drop_pct": 15.0,       # diversity loss: MTLD fell this much AND TTR fell
                                 # by more than ttr_drop (MTLD alone is too jumpy)
    "asl_growth": 3.0,           # flattening: mean sentence length grew this much ...
    "cv_drop": 0.05,             # ... while sentence-length CV fell this much
}


def protected_spans(text):
    found = Counter()
    for _, pattern in SPAN_PATTERNS:
        for m in pattern.finditer(text):
            span = m.group(0).strip()
            if span:
                found[span] += 1
    return found


def missing_spans(before, after):
    b, a = protected_spans(before), protected_spans(after)
    out = []
    for span, n in sorted(b.items()):
        if a.get(span, 0) < n:
            out.append({"span": span, "before": n, "after": a.get(span, 0)})
    return out


def _profile(text):
    prose = M.prose_text(text)
    words = M.tokenize(prose)
    s = M.sentence_stats(prose)
    return {"words": len(words), "ttr": M.ttr(words) if words else 0.0,
            "mtld": M.mtld(words) if len(words) >= 100 else None,
            "asl": s.get("mean"), "cv": s.get("cv")}


def drift(before, after):
    b, a = _profile(before), _profile(after)
    t = THRESHOLDS
    findings = []
    growth = 100.0 * (a["words"] - b["words"]) / max(1, b["words"])
    if growth > t["word_growth_pct"] and b["ttr"] - a["ttr"] > t["ttr_drop"]:
        findings.append("PADDING: %+.1f%% words while TTR fell %.3f -> %.3f"
                        % (growth, b["ttr"], a["ttr"]))
    if (b["mtld"] and a["mtld"] and 100.0 * (b["mtld"] - a["mtld"]) / b["mtld"] > t["mtld_drop_pct"]
            and b["ttr"] - a["ttr"] > t["ttr_drop"]):
        findings.append("DIVERSITY LOSS: MTLD %.1f -> %.1f" % (b["mtld"], a["mtld"]))
    if (b["asl"] and a["asl"] and b["cv"] is not None and a["cv"] is not None
            and a["asl"] - b["asl"] >= t["asl_growth"] and b["cv"] - a["cv"] >= t["cv_drop"]):
        findings.append("FLATTENING: mean sentence length %.1f -> %.1f, CV %.2f -> %.2f"
                        % (b["asl"], a["asl"], b["cv"], a["cv"]))
    return {"before": b, "after": a, "word_growth_pct": growth, "findings": findings}


def check(before, after):
    missing = missing_spans(before, after)
    d = drift(before, after)
    violations = ["MISSING SPAN: %r (%d -> %d)" % (m["span"], m["before"], m["after"])
                  for m in missing] + d["findings"]
    return {"clean": not violations, "violations": violations,
            "missing": missing, "drift": d}
