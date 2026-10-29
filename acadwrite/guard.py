"""Revision guard: protected spans survive, and the revision does not degrade.

Run after every revise/humanize pass:  acadwrite guard BEFORE AFTER

  1. Protected spans (numbers with units or %, citations, DOIs, URLs, CVE/RFC
     ids, acronyms, inline code) must survive as the same MULTISET. Spans are
     compared canonically, so pure formatting edits are clean: 0.5 -> .5,
     1,000 -> 1000, "50 %" -> "50%", (Smith, 2020) -> (Smith 2020), and an IEEE
     citation merge [1], [2] -> [1, 2]. Digits inside a citation, URL, DOI,
     RFC or code span are not counted twice.
  2. Drift: the measured humanizer signature (padding + lower diversity,
     longer and more uniform sentences) fails the pass; so does deleting a
     large share of the text. Legitimate finishing edits (reordering,
     punctuation, adding a limitations paragraph) stay clean.
Exit codes: 0 clean, 2 violation.
"""
import re
from collections import Counter

from . import metrics as M

# Word units end with \b; the percent sign does not, so it is a separate
# alternative — appending \b to '%' makes it unmatchable before a space.
UNIT = (r"(?:GB|MB|KB|TB|MiB|GiB|MHz|GHz|kHz|Hz|ms|s|sec|seconds|minutes|"
        r"hours|min|hrs|bytes?|bits?|Mbit/s|Gbit/s|kbit/s|km/h|kg|mg|mL|L|kV|"
        r"V|mA|A|W|kW|\u00b0C|K)")
NUMBER_RE = re.compile(
    r"(?<![\w.])(?P<sign>[+\-\u2212])?(?:\d+(?:[.,]\d+)*|\.\d+)"
    r"(?:\s?%|\s?" + UNIT + r"\b)?(?!\w)(?!\.\d)")
CITATION_RE = re.compile(r"\[(\d+(?:\s*[-,\u2013]\s*\d+)*)\]")
AUTHOR_YEAR_RE = re.compile(
    r"\(([A-Z][A-Za-z'\u2019\-]+)(?: et al\.?)?,? (\d{4})([a-z])?\)")
CODE_RE = re.compile(r"`[^`\n]+`")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s,;)\]]+")
CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,}\b")
RFC_RE = re.compile(r"\bRFC\s?\d{3,5}\b")
ACRONYM_RE = re.compile(r"\b[A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)*\b")

THRESHOLDS = {
    "word_growth_pct": 10.0,     # padding: words grew by more than this ...
    "ttr_drop": 0.05,            # ... while TTR fell by more than this
                                 # (a legitimate new paragraph drops TTR ~0.03;
                                 # measured humanizer padding drops it ~0.09)
    "mtld_drop_pct": 15.0,       # diversity loss: MTLD fell this much AND TTR fell
    "asl_growth": 3.0,           # flattening: mean sentence length grew this much ...
    "cv_drop": 0.05,             # ... while sentence-length CV fell this much
    "text_loss_pct": 25.0,       # deleting more than a quarter of the words fails
}


def _number_key(m):
    raw = m.group(0)
    sign = -1 if m.group("sign") in ("-", "\u2212") else 1
    mm = re.match(r"^[+\-\u2212]?([\d.,]+)\s?(.*)$", raw)
    if not mm:
        return ("number", raw)
    digits, unit = mm.group(1), mm.group(2).lower()
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", digits):
        value = float(digits.replace(",", ""))          # thousands separators
    else:
        value = float(digits.replace(",", "."))         # decimal comma or dot
    return ("number", sign * value, unit)


def _author_year_key(m):
    return ("author_year", m.group(1).lower().replace("\u2019", "'"),
            int(m.group(2)), (m.group(3) or "").lower())


def _citation_numbers(m):
    numbers = set()
    for part in re.split(r",", m.group(1)):
        part = part.strip()
        rng = re.match(r"^(\d+)\s*[-,\u2013]\s*(\d+)$", part)
        if rng:
            lo, hi = int(rng.group(1)), int(rng.group(2))
            if 0 < hi - lo <= 50:
                numbers.update(range(lo, hi + 1))
            else:
                numbers.update((lo, hi))
        elif part.isdigit():
            numbers.add(int(part))
    return numbers


def _span_index(text):
    """canonical key -> {'text': display, 'count': n}."""
    index = {}

    def add(key, display):
        entry = index.setdefault(key, {"text": display, "count": 0})
        entry["count"] += 1

    protected = []

    def keep(pattern):
        spans = []
        for m in pattern.finditer(text):
            protected.append((m.start(), m.end()))
            spans.append(m)
        return spans

    for m in keep(CODE_RE):
        add(("code", m.group(0)), m.group(0))
    for m in keep(URL_RE):
        add(("url", m.group(0)), m.group(0))
    for m in keep(DOI_RE):
        add(("doi", m.group(0).lower().rstrip(".")), m.group(0).strip())
    for m in keep(CVE_RE):
        add(("cve", m.group(0)), m.group(0))
    for m in keep(RFC_RE):
        add(("rfc", re.sub(r"\s+", " ", m.group(0)).upper()), m.group(0).strip())
    for m in keep(CITATION_RE):
        for n in _citation_numbers(m):
            add(("citation", n), "[%d]" % n)
    for m in keep(AUTHOR_YEAR_RE):
        add(_author_year_key(m), m.group(0))

    def overlaps(m):
        return any(m.start() < e and s < m.end() for s, e in protected)

    for m in NUMBER_RE.finditer(text):
        if overlaps(m):
            continue
        protected.append((m.start(), m.end()))
        add(_number_key(m), m.group(0).strip())
    for m in ACRONYM_RE.finditer(text):
        if overlaps(m):
            continue
        add(("acronym", m.group(0)), m.group(0))
    return index


def protected_spans(text):
    """Display-text Counter of protected spans (kept for callers/tests)."""
    return Counter({v["text"]: v["count"] for v in _span_index(text).values()})


def missing_spans(before, after):
    b, a = _span_index(before), _span_index(after)
    out = []
    for key, entry in sorted(b.items(), key=lambda kv: str(kv[0])):
        have = a.get(key, {"count": 0})["count"]
        if have < entry["count"]:
            out.append({"span": entry["text"], "before": entry["count"], "after": have})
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
    if b["words"] >= 50 and -growth > t["text_loss_pct"]:
        findings.append("TEXT LOSS: %d -> %d words (%+.1f%%)"
                        % (b["words"], a["words"], growth))
    return {"before": b, "after": a, "word_growth_pct": growth, "findings": findings}


def check(before, after):
    missing = missing_spans(before, after)
    d = drift(before, after)
    violations = ["MISSING SPAN: %r (%d -> %d)" % (m["span"], m["before"], m["after"])
                  for m in missing] + d["findings"]
    return {"clean": not violations, "violations": violations,
            "missing": missing, "drift": d}
